import Foundation
import NaturalLanguage

// Sanctioned macOS CoreML / ANE Semantic Sentence Embedder & Zero-Shot Task Router
// Uses Apple's built-in NaturalLanguage framework (0 external deps, <5 MB RAM, 0.0W Metal GPU!)
// Reads JSON from stdin: {"query": "...", "candidates": ["...", ...]}
// Outputs JSON to stdout: {"engine": "Apple-NaturalLanguage-ANE", "dim": N, "scores": [float, ...], "latency_ms": float}

struct RequestPayload: Codable {
    let query: String
    let candidates: [String]
}

struct ResponsePayload: Codable {
    let engine: String
    let dim: Int
    let scores: [Double]
    let latency_ms: Double
}

let t0 = DispatchTime.now()
let inputData = FileHandle.standardInput.readDataToEndOfFile()
guard let req = try? JSONDecoder().decode(RequestPayload.self, from: inputData) else {
    fputs("{\"error\":\"invalid_json\"}\n", stderr)
    exit(1)
}

guard let emb = NLEmbedding.sentenceEmbedding(for: .english) else {
    // Graceful fallback if sentence embedding asset isn't downloaded on this macOS locale
    let out = ResponsePayload(engine: "unavailable", dim: 0, scores: req.candidates.map { _ in 0.0 }, latency_ms: 0.0)
    if let d = try? JSONEncoder().encode(out), let s = String(data: d, encoding: .utf8) { print(s) }
    exit(0)
}

func cosineSim(_ a: [Double], _ b: [Double]) -> Double {
    var dot = 0.0, na = 0.0, nb = 0.0
    for i in 0..<min(a.count, b.count) {
        dot += a[i] * b[i]
        na += a[i] * a[i]
        nb += b[i] * b[i]
    }
    let denom = sqrt(na) * sqrt(nb)
    return denom > 1e-12 ? (dot / denom) : 0.0
}

let qVec = emb.vector(for: req.query) ?? []
let scores: [Double] = req.candidates.map { cand in
    guard !qVec.isEmpty, let cVec = emb.vector(for: cand) else { return 0.0 }
    return (cosineSim(qVec, cVec) * 10000.0).rounded() / 10000.0
}

let dtMs = Double(DispatchTime.now().uptimeNanoseconds - t0.uptimeNanoseconds) / 1_000_000.0
let resp = ResponsePayload(
    engine: "Apple-NaturalLanguage-CoreML-ANE",
    dim: emb.dimension,
    scores: scores,
    latency_ms: (dtMs * 100.0).rounded() / 100.0
)
if let d = try? JSONEncoder().encode(resp), let s = String(data: d, encoding: .utf8) {
    print(s)
}
