import Foundation

class StorageService: ObservableObject {
    static let shared = StorageService()

    @Published var personas: [Persona] = []

    private let personasKey = "pf_personas"

    init() {
        load()
    }

    func load() {
        guard let data = UserDefaults.standard.data(forKey: personasKey),
              let decoded = try? JSONDecoder().decode([Persona].self, from: data)
        else { return }
        personas = decoded
    }

    func save() {
        guard let data = try? JSONEncoder().encode(personas) else { return }
        UserDefaults.standard.set(data, forKey: personasKey)
    }

    func add(_ persona: Persona) {
        personas.append(persona)
        save()
    }

    func delete(_ persona: Persona) {
        personas.removeAll { $0.id == persona.id }
        save()
    }

    func deleteAll() {
        personas = []
        UserDefaults.standard.removeObject(forKey: personasKey)
    }
}
