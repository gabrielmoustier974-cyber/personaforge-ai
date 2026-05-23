import SwiftUI

struct PersonaListView: View {
    @ObservedObject private var storage = StorageService.shared
    @State private var showCreate = false
    @State private var showDeleteConfirm = false
    @State private var toDelete: Persona?

    var body: some View {
        NavigationView {
            Group {
                if storage.personas.isEmpty {
                    VStack(spacing: 20) {
                        Image(systemName: "person.badge.plus")
                            .font(.system(size: 60))
                            .foregroundColor(.purple)
                        Text("Aucun persona")
                            .font(.title3.bold())
                        Text("Créez votre premier personnage fictif")
                            .foregroundColor(.secondary)
                        Button("Créer un persona") { showCreate = true }
                            .buttonStyle(.borderedProminent)
                            .tint(.purple)
                    }
                } else {
                    List {
                        ForEach(storage.personas.reversed()) { persona in
                            NavigationLink(destination: PersonaDetailView(persona: persona)) {
                                PersonaRow(persona: persona)
                            }
                        }
                        .onDelete { indexSet in
                            let reversed = Array(storage.personas.reversed())
                            indexSet.forEach { i in
                                if let idx = storage.personas.firstIndex(where: { $0.id == reversed[i].id }) {
                                    storage.personas.remove(at: idx)
                                    storage.save()
                                }
                            }
                        }
                    }
                    .listStyle(.insetGrouped)
                }
            }
            .navigationTitle("Mes Personas")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button { showCreate = true } label: {
                        Image(systemName: "plus")
                    }
                }
            }
            .sheet(isPresented: $showCreate) {
                CreatePersonaView()
            }
        }
    }
}

struct PersonaRow: View {
    let persona: Persona
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack {
                Text(persona.name).font(.headline)
                Spacer()
                Text(persona.niche)
                    .font(.caption)
                    .padding(.horizontal, 8).padding(.vertical, 3)
                    .background(Color.purple.opacity(0.2))
                    .foregroundColor(.purple)
                    .cornerRadius(8)
            }
            Text("\(persona.age) ans · \(persona.isFictional ? "Fictif" : "Avec consentement")")
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .padding(.vertical, 4)
    }
}

struct PersonaDetailView: View {
    let persona: Persona
    @State private var showGenerate = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Group {
                    InfoRow(label: "Nom", value: persona.name)
                    InfoRow(label: "Âge fictif", value: "\(persona.age) ans")
                    InfoRow(label: "Niche", value: persona.niche)
                    InfoRow(label: "Personnalité", value: persona.personality)
                    InfoRow(label: "Style", value: persona.style)
                    InfoRow(label: "Description physique", value: persona.physicalDescription)
                    InfoRow(label: "Limites", value: persona.limits)
                }
                .padding(.horizontal)

                Button {
                    showGenerate = true
                } label: {
                    Label("Générer du contenu", systemImage: "wand.and.stars")
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(Color.purple)
                        .foregroundColor(.white)
                        .cornerRadius(14)
                }
                .padding(.horizontal)
                .padding(.top, 8)
            }
            .padding(.vertical)
        }
        .navigationTitle(persona.name)
        .sheet(isPresented: $showGenerate) {
            GenerateView(preselectedPersona: persona)
        }
    }
}

struct InfoRow: View {
    let label: String
    let value: String
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(label).font(.caption).foregroundColor(.secondary)
            Text(value).font(.body)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color(uiColor: .secondarySystemBackground))
        .cornerRadius(10)
    }
}
