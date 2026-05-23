import Foundation

struct Persona: Identifiable, Codable {
    var id: String = UUID().uuidString
    var name: String
    var age: Int
    var niche: String
    var personality: String
    var style: String
    var physicalDescription: String
    var limits: String
    var isFictional: Bool = true
    var createdAt: Date = Date()

    enum CodingKeys: String, CodingKey {
        case id, name, age, niche, personality, style
        case physicalDescription = "physical_description"
        case limits, isFictional = "is_fictional"
        case createdAt = "created_at"
    }
}

struct Variation {
    var hair: String = "long flowing brunette hair"
    var outfit: String = "fitted gym leggings and sports bra"
    var makeup: String = "no-makeup fresh skin look"
    var setting: String = "minimalist modern apartment"
    var pose: String = "looking directly at camera"
    var action: String = "smiling warmly"
    var lighting: String = "golden hour — warm amber sunlight"
    var tikTokStyle: String = "clean minimal aesthetic lifestyle"
    var faceAngle: String = "Face caméra (0°)"
}

struct GeneratedContent: Identifiable {
    var id = UUID()
    var imageData: Data?
    var seed: Int
    var prompt: String
    var script: TikTokScript
    var createdAt: Date = Date()
}

struct TikTokScript {
    var hook: String
    var screenText: String
    var scene: String
    var caption: String
    var hashtags: [String]
    var duration: String = "5–8 secondes"
}

// Niches disponibles
let availableNiches = ["fitness", "lifestyle", "luxe", "étudiant", "mode", "beauté"]
