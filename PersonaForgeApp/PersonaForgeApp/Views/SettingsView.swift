import SwiftUI

struct SettingsView: View {
    @ObservedObject private var storage = StorageService.shared
    @State private var showDeleteConfirm = false

    var body: some View {
        NavigationView {
            Form {
                Section("À propos") {
                    LabeledContent("Version", value: "1.0.0")
                    LabeledContent("Image API", value: "Pollinations.ai (gratuit)")
                    LabeledContent("Stockage", value: "Local sur l'appareil")
                    LabeledContent("Données en ligne", value: "Aucune")
                }

                Section("Statistiques") {
                    LabeledContent("Personas créés", value: "\(storage.personas.count)")
                }

                Section {
                    VStack(alignment: .leading, spacing: 6) {
                        Label("Règles éthiques", systemImage: "shield.checkered")
                            .font(.headline)
                        Text("• Personnages fictifs uniquement\n• Consentement requis pour toute photo réelle\n• Pas d'usurpation d'identité\n• Pas de copie de célébrité/influenceur\n• Contenu respectueux et légal uniquement")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                    .padding(.vertical, 4)
                } header: {
                    Text("Éthique & Légal")
                }

                Section {
                    Button(role: .destructive) {
                        showDeleteConfirm = true
                    } label: {
                        Label("Supprimer toutes les données", systemImage: "trash")
                    }
                } header: {
                    Text("Données")
                } footer: {
                    Text("Supprime tous vos personas et données locales. Action irréversible.")
                }
            }
            .navigationTitle("Réglages")
            .confirmationDialog("Supprimer toutes les données ?", isPresented: $showDeleteConfirm, titleVisibility: .visible) {
                Button("Supprimer définitivement", role: .destructive) {
                    storage.deleteAll()
                }
                Button("Annuler", role: .cancel) {}
            } message: {
                Text("Cette action est irréversible.")
            }
        }
    }
}
