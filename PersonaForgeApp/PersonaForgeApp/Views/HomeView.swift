import SwiftUI

struct HomeView: View {
    @ObservedObject private var storage = StorageService.shared

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {

                    // Header
                    VStack(alignment: .leading, spacing: 4) {
                        Text("🎭 PersonaForge AI")
                            .font(.largeTitle.bold())
                        Text("Crée des personnages fictifs et génère du contenu TikTok / Reels.")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                    }
                    .padding(.horizontal)

                    // Stats
                    HStack(spacing: 12) {
                        StatCard(value: "\(storage.personas.count)", label: "Personas")
                        StatCard(value: "∞", label: "Générations")
                        StatCard(value: "Free", label: "Plan")
                    }
                    .padding(.horizontal)

                    // Règles éthiques
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Utilisation éthique uniquement", systemImage: "shield.checkered")
                            .font(.headline)
                            .foregroundColor(.purple)
                        Text("Personnages fictifs uniquement · Consentement requis · Pas d'usurpation d'identité")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                    .padding()
                    .background(Color.purple.opacity(0.1))
                    .cornerRadius(12)
                    .padding(.horizontal)

                    // Personas récents
                    if !storage.personas.isEmpty {
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Personas récents")
                                .font(.headline)
                                .padding(.horizontal)

                            ScrollView(.horizontal, showsIndicators: false) {
                                HStack(spacing: 12) {
                                    ForEach(storage.personas.suffix(5).reversed()) { persona in
                                        PersonaMiniCard(persona: persona)
                                    }
                                }
                                .padding(.horizontal)
                            }
                        }
                    } else {
                        NavigationLink(destination: CreatePersonaView()) {
                            Label("Créer mon premier persona", systemImage: "plus.circle.fill")
                                .font(.headline)
                                .frame(maxWidth: .infinity)
                                .padding()
                                .background(Color.purple)
                                .foregroundColor(.white)
                                .cornerRadius(14)
                                .padding(.horizontal)
                        }
                    }

                    Spacer(minLength: 40)
                }
                .padding(.top)
            }
            .navigationBarHidden(true)
            .background(Color(uiColor: .systemBackground))
        }
    }
}

struct StatCard: View {
    let value: String
    let label: String

    var body: some View {
        VStack(spacing: 4) {
            Text(value).font(.title2.bold())
            Text(label).font(.caption).foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding(12)
        .background(Color(uiColor: .secondarySystemBackground))
        .cornerRadius(12)
    }
}

struct PersonaMiniCard: View {
    let persona: Persona

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(persona.name).font(.headline)
            Text("\(persona.age) ans · \(persona.niche)")
                .font(.caption).foregroundColor(.secondary)
            Text(String(persona.physicalDescription.prefix(60)) + "…")
                .font(.caption2).foregroundColor(.secondary)
                .lineLimit(2)
        }
        .padding(12)
        .frame(width: 180)
        .background(Color(uiColor: .secondarySystemBackground))
        .cornerRadius(12)
    }
}
