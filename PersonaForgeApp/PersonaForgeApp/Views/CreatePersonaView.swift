import SwiftUI

struct CreatePersonaView: View {
    @Environment(\.dismiss) private var dismiss
    @ObservedObject private var storage = StorageService.shared

    @State private var name = ""
    @State private var age = 24
    @State private var niche = "lifestyle"
    @State private var personality = ""
    @State private var style = ""
    @State private var physicalDescription = ""
    @State private var limits = "Personnage entièrement fictif. Contenu positif et éthique uniquement."
    @State private var isFictional = true
    @State private var consentChecked = false

    @State private var errorMessage = ""
    @State private var showError = false

    // Célébrités à bloquer (liste partielle)
    private let blockedNames = ["beyoncé", "beyonce", "rihanna", "taylor swift", "kim kardashian",
                                "kylie jenner", "selena gomez", "ariana grande", "dua lipa",
                                "billie eilish", "cristiano ronaldo", "messi", "elon musk"]

    var body: some View {
        NavigationView {
            Form {
                // Consentement — obligatoire
                Section {
                    Toggle(isOn: $consentChecked) {
                        Text("Je confirme avoir les droits ou le consentement pour créer ce persona. Je ne copie pas une personne réelle sans accord.")
                            .font(.footnote)
                    }
                    .tint(.purple)
                } header: {
                    Text("Consentement obligatoire")
                } footer: {
                    Text("Sans cette confirmation, vous ne pouvez pas continuer.")
                        .foregroundColor(consentChecked ? .secondary : .red)
                }

                Section("Identité du persona") {
                    TextField("Nom fictif (ex : Axelle, Lola…)", text: $name)
                    Stepper("Âge fictif : \(age) ans", value: $age, in: 18...80)
                    Picker("Niche", selection: $niche) {
                        ForEach(availableNiches, id: \.self) { Text($0) }
                    }
                    Toggle("Personnage entièrement fictif", isOn: $isFictional)
                        .tint(.purple)
                }

                Section("Description") {
                    TextField("Personnalité", text: $personality, axis: .vertical)
                        .lineLimit(3...6)
                    TextField("Style vestimentaire", text: $style, axis: .vertical)
                        .lineLimit(2...4)
                    TextField("Description physique générale (ne mentionnez aucune vraie personne)", text: $physicalDescription, axis: .vertical)
                        .lineLimit(3...6)
                }

                Section("Limites à respecter") {
                    TextField("Limites", text: $limits, axis: .vertical)
                        .lineLimit(2...4)
                }

                Section {
                    Button("Créer le persona") {
                        createPersona()
                    }
                    .frame(maxWidth: .infinity)
                    .foregroundColor(.white)
                    .listRowBackground(Color.purple)
                    .disabled(!consentChecked || name.trimmingCharacters(in: .whitespaces).isEmpty)
                }
            }
            .navigationTitle("Nouveau persona")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Annuler") { dismiss() }
                }
            }
            .alert("Problème", isPresented: $showError) {
                Button("OK", role: .cancel) {}
            } message: {
                Text(errorMessage)
            }
        }
    }

    private func createPersona() {
        let trimmed = name.trimmingCharacters(in: .whitespaces).lowercased()

        // Blocage célébrités
        if blockedNames.contains(where: { trimmed.contains($0) }) {
            errorMessage = "Ce nom correspond à une personnalité publique connue. Choisissez un nom entièrement fictif."
            showError = true
            return
        }

        if physicalDescription.isEmpty {
            errorMessage = "La description physique est obligatoire."
            showError = true
            return
        }

        let persona = Persona(
            name: name.trimmingCharacters(in: .whitespaces),
            age: age,
            niche: niche,
            personality: personality,
            style: style,
            physicalDescription: physicalDescription,
            limits: limits,
            isFictional: isFictional
        )

        storage.add(persona)
        dismiss()
    }
}
