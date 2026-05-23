import Foundation

class PromptService {
    static let shared = PromptService()

    func buildImagePrompt(persona: Persona, variation: Variation) -> String {
        return """
        Fictional AI generated character, \(persona.physicalDescription), \
        \(variation.hair), \(variation.makeup), wearing \(variation.outfit), \
        \(variation.faceAngle) view, \(variation.pose), in \(variation.setting), \(variation.lighting), \
        \(variation.tikTokStyle), \(persona.niche) content creator aesthetic, \
        vertical 9:16 portrait format, photorealistic, ultra high quality, \
        sharp facial details, consistent fictional identity, \
        not based on any real individual, original character design, \
        professional social media photography, cinematic depth of field, \
        watermark 'AI generated character' in bottom corner
        """
    }

    func buildNegativePrompt() -> String {
        return "deformed face, deformed hands, bad anatomy, ugly, blurry, low quality, watermark, uncanny valley, copy of real person, nsfw, explicit, violence, duplicate"
    }

    func generateScript(persona: Persona, variation: Variation) -> TikTokScript {
        let hooks: [String: [String]] = [
            "fitness": ["POV : tu commences ta transformation 💪", "Ce que personne ne te dit sur le fitness 🔥", "Ma routine qui a tout changé ☀️"],
            "lifestyle": ["Mon morning routine qui a tout changé ✨", "Ce détail qui fait toute la différence 💫", "POV : ta vie idéale commence maintenant 🌟"],
            "luxe": ["Pourquoi j'ai craqué pour ça 💎", "L'upgrade qui a tout changé 👑", "POV : on monte d'un niveau 🚀"],
            "étudiant": ["Comment je révise sans me stresser 📚", "Mes tips pour rester focus 🎯", "Ce qui m'a sauvé pendant les partiels"],
            "mode": ["Tenue du moment 🔥 oui ou non ?", "J'ai stylé ça pour moins de 40€ 👗", "Ce combo qui fait tout 💯"],
            "beauté": ["Mon secret pour ce teint 🌟", "GRWM pour une soirée spéciale 💄", "5 minutes pour ce look ⚡"],
        ]
        let hashtags: [String: [String]] = [
            "fitness": ["#fitness", "#workout", "#transformation", "#fitnessmotivation", "#sport", "#gym", "#fitlife"],
            "lifestyle": ["#lifestyle", "#dayinmylife", "#morningroutine", "#aesthetic", "#goals", "#inspiration"],
            "luxe": ["#luxury", "#luxurylifestyle", "#fashion", "#style", "#premium", "#glamour"],
            "étudiant": ["#etudiant", "#student", "#study", "#productivity", "#studytips", "#focus"],
            "mode": ["#fashion", "#style", "#ootd", "#outfit", "#mode", "#fashionista", "#lookdujour"],
            "beauté": ["#beauty", "#makeup", "#grwm", "#skincare", "#beaute", "#glowup", "#selfcare"],
        ]

        let niche = persona.niche
        let nicheHooks = hooks[niche] ?? hooks["lifestyle"]!
        let nicheHashtags = hashtags[niche] ?? hashtags["lifestyle"]!
        let hook = nicheHooks.randomElement() ?? nicheHooks[0]
        let selected = Array(nicheHashtags.shuffled().prefix(7))

        let caption = "La vie que tu veux commence par les choix que tu fais aujourd'hui 🌟\n\(selected.joined(separator: " "))"

        let scene = """
        **[0s–1s]** Plan large : \(persona.name) dans \(variation.setting).
        **[1s–3s]** Zoom progressif — expression \(persona.personality.prefix(30))…
        **[3s–5s]** \(variation.pose) — \(variation.action).
        **[5s–7s]** Plan serré, regard direct caméra.
        **[7s–8s]** Cut dynamique.
        > Personnage fictif IA — ajouter watermark « AI generated character »
        """

        return TikTokScript(
            hook: hook,
            screenText: "AI Character ✨",
            scene: scene,
            caption: caption,
            hashtags: selected
        )
    }
}
