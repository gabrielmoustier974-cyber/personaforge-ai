import Foundation
import UIKit

class PollinationsService {
    static let shared = PollinationsService()

    private let base = "https://image.pollinations.ai/prompt"

    // Génère une image 9:16 (576×1024) via Pollinations.ai
    // 100% gratuit, aucune clé API
    func generateImage(
        prompt: String,
        model: String = "flux",
        seed: Int? = nil,
        width: Int = 576,
        height: Int = 1024
    ) async -> Result<(UIImage, Int), PollinationsError> {
        let usedSeed = seed ?? Int.random(in: 1...999_999)

        let cleanPrompt = String(prompt.prefix(1800))
            .addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? ""

        let urlString = "\(base)/\(cleanPrompt)?width=\(width)&height=\(height)&model=\(model)&seed=\(usedSeed)&nologo=true&enhance=false"

        guard let url = URL(string: urlString) else {
            return .failure(.invalidURL)
        }

        do {
            let (data, response) = try await URLSession.shared.data(from: url)

            guard let http = response as? HTTPURLResponse, http.statusCode == 200 else {
                return .failure(.serverError)
            }

            guard let image = UIImage(data: data) else {
                return .failure(.invalidImageData)
            }

            return .success((image, usedSeed))

        } catch {
            return .failure(.networkError(error.localizedDescription))
        }
    }
}

enum PollinationsError: LocalizedError {
    case invalidURL
    case serverError
    case invalidImageData
    case networkError(String)

    var errorDescription: String? {
        switch self {
        case .invalidURL:        return "URL invalide."
        case .serverError:       return "Erreur serveur Pollinations.ai. Réessayez."
        case .invalidImageData:  return "Image invalide reçue."
        case .networkError(let msg): return "Erreur réseau : \(msg)"
        }
    }
}
