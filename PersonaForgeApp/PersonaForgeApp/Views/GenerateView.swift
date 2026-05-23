import SwiftUI

struct GenerateView: View {
    var preselectedPersona: Persona? = nil

    @ObservedObject private var storage = StorageService.shared
    @State private var selectedPersonaIndex = 0
    @State private var variation = Variation()

    @State private var generatedImage: UIImage? = nil
    @State private var generatedSeed: Int = 0
    @State private var generatedScript: TikTokScript? = nil
    @State private var isGeneratingImage = false
    @State private var isGeneratingScript = false
    @State private var errorMessage = ""
    @State private var showError = false
    @State private var showShareSheet = false
    @State private var shareItems: [Any] = []

    private let pollinations = PollinationsService.shared
    private let promptSvc = PromptService.shared

    // Personas dispo (vrais + exemples)
    private var allPersonas: [Persona] {
        if storage.personas.isEmpty {
            return [
                Persona(name: "Axelle", age: 26, niche: "fitness", personality: "Déterminée et inspirante", style: "Athleisure premium", physicalDescription: "Femme fictive, cheveux bruns longs, carrure athlétique, regard intense", limits: "Fictif uniquement"),
                Persona(name: "Lola", age: 23, niche: "mode", personality: "Solaire et fun", style: "Casual chic pastel", physicalDescription: "Femme fictive, cheveux blonds mi-longs, sourire lumineux, silhouette sportive", limits: "Fictif uniquement")
            ]
        }
        return storage.personas
    }

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 20) {

                    // Sélection du persona
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Persona").font(.headline).padding(.horizontal)
                        ScrollView(.horizontal, showsIndicators: false) {
                            HStack(spacing: 10) {
                                ForEach(Array(allPersonas.enumerated()), id: \.1.id) { i, persona in
                                    PersonaChip(persona: persona, isSelected: selectedPersonaIndex == i) {
                                        selectedPersonaIndex = i
                                    }
                                }
                            }
                            .padding(.horizontal)
                        }
                    }

                    Divider().padding(.horizontal)

                    // Variation rapide
                    VStack(alignment: .leading, spacing: 12) {
                        Text("Style").font(.headline).padding(.horizontal)
                        VariationPicker(label: "Tenue", options: outfitOptions, selection: $variation.outfit)
                        VariationPicker(label: "Décor", options: settingOptions, selection: $variation.setting)
                        VariationPicker(label: "Lumière", options: lightingOptions, selection: $variation.lighting)
                        VariationPicker(label: "Angle", options: angleOptions, selection: $variation.faceAngle)
                    }

                    Divider().padding(.horizontal)

                    // Génération image
                    VStack(spacing: 12) {
                        if let image = generatedImage {
                            Image(uiImage: image)
                                .resizable()
                                .aspectRatio(9/16, contentMode: .fit)
                                .cornerRadius(16)
                                .padding(.horizontal)

                            HStack(spacing: 12) {
                                Button {
                                    shareImage(image)
                                } label: {
                                    Label("Partager", systemImage: "square.and.arrow.up")
                                        .frame(maxWidth: .infinity)
                                        .padding(12)
                                        .background(Color.purple)
                                        .foregroundColor(.white)
                                        .cornerRadius(12)
                                }

                                Button {
                                    saveImageToPhotos(image)
                                } label: {
                                    Label("Sauvegarder", systemImage: "photo.badge.plus")
                                        .frame(maxWidth: .infinity)
                                        .padding(12)
                                        .background(Color(uiColor: .secondarySystemBackground))
                                        .cornerRadius(12)
                                }
                            }
                            .padding(.horizontal)

                            Text("Seed : \(generatedSeed)").font(.caption).foregroundColor(.secondary)
                        }

                        Button {
                            Task { await generateImage() }
                        } label: {
                            Group {
                                if isGeneratingImage {
                                    ProgressView().tint(.white)
                                } else {
                                    Label(generatedImage == nil ? "Générer l'image (Gratuit)" : "Regénérer", systemImage: "wand.and.stars")
                                }
                            }
                            .frame(maxWidth: .infinity)
                            .padding()
                            .background(isGeneratingImage ? Color.gray : Color.purple)
                            .foregroundColor(.white)
                            .cornerRadius(14)
                        }
                        .disabled(isGeneratingImage)
                        .padding(.horizontal)

                        Text("Pollinations.ai · 100% gratuit · format 9:16")
                            .font(.caption2)
                            .foregroundColor(.secondary)
                    }

                    Divider().padding(.horizontal)

                    // Script TikTok
                    VStack(alignment: .leading, spacing: 12) {
                        Text("Script TikTok / Reels").font(.headline).padding(.horizontal)

                        if let script = generatedScript {
                            ScriptCard(script: script)
                                .padding(.horizontal)
                        }

                        Button {
                            generateScript()
                        } label: {
                            Label(generatedScript == nil ? "Générer le script" : "Nouveau script", systemImage: "text.bubble")
                                .frame(maxWidth: .infinity)
                                .padding()
                                .background(Color(uiColor: .secondarySystemBackground))
                                .cornerRadius(14)
                        }
                        .padding(.horizontal)
                    }

                    Spacer(minLength: 40)
                }
                .padding(.top)
            }
            .navigationTitle("Générer")
            .alert("Erreur", isPresented: $showError) {
                Button("OK", role: .cancel) {}
            } message: {
                Text(errorMessage)
            }
            .sheet(isPresented: $showShareSheet) {
                ShareSheet(items: shareItems)
            }
        }
        .onAppear {
            if let preselected = preselectedPersona,
               let idx = allPersonas.firstIndex(where: { $0.id == preselected.id }) {
                selectedPersonaIndex = idx
            }
        }
    }

    // MARK: — Actions

    private func generateImage() async {
        isGeneratingImage = true
        let persona = allPersonas[min(selectedPersonaIndex, allPersonas.count - 1)]
        let prompt = promptSvc.buildImagePrompt(persona: persona, variation: variation)
        let result = await pollinations.generateImage(prompt: prompt, model: "flux")
        isGeneratingImage = false
        switch result {
        case .success(let (image, seed)):
            generatedImage = image
            generatedSeed = seed
        case .failure(let error):
            errorMessage = error.localizedDescription
            showError = true
        }
    }

    private func generateScript() {
        let persona = allPersonas[min(selectedPersonaIndex, allPersonas.count - 1)]
        generatedScript = promptSvc.generateScript(persona: persona, variation: variation)
    }

    private func shareImage(_ image: UIImage) {
        var items: [Any] = [image]
        if let script = generatedScript {
            items.append("\(script.hook)\n\n\(script.caption)\n\nAI generated character — PersonaForge AI")
        }
        shareItems = items
        showShareSheet = true
    }

    private func saveImageToPhotos(_ image: UIImage) {
        UIImageWriteToSavedPhotosAlbum(image, nil, nil, nil)
    }
}

// MARK: — Sous-composants

struct PersonaChip: View {
    let persona: Persona
    let isSelected: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(spacing: 2) {
                Text(persona.name).font(.subheadline.bold())
                Text(persona.niche).font(.caption2).foregroundColor(.secondary)
            }
            .padding(.horizontal, 14).padding(.vertical, 10)
            .background(isSelected ? Color.purple : Color(uiColor: .secondarySystemBackground))
            .foregroundColor(isSelected ? .white : .primary)
            .cornerRadius(20)
        }
    }
}

struct VariationPicker: View {
    let label: String
    let options: [String]
    @Binding var selection: String

    var body: some View {
        HStack {
            Text(label).font(.subheadline).foregroundColor(.secondary)
                .frame(width: 70, alignment: .leading)
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 6) {
                    ForEach(options, id: \.self) { opt in
                        Button(opt) { selection = opt }
                            .font(.caption)
                            .padding(.horizontal, 10).padding(.vertical, 6)
                            .background(selection == opt ? Color.purple.opacity(0.2) : Color(uiColor: .tertiarySystemBackground))
                            .foregroundColor(selection == opt ? .purple : .secondary)
                            .cornerRadius(10)
                    }
                }
                .padding(.horizontal, 4)
            }
        }
        .padding(.horizontal)
    }
}

struct ScriptCard: View {
    let script: TikTokScript
    @State private var copied = false

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label(script.hook, systemImage: "bolt.fill")
                .font(.subheadline.bold())
                .foregroundColor(.purple)

            Text(script.caption).font(.caption)

            Text(script.hashtags.joined(separator: " "))
                .font(.caption).foregroundColor(.purple)

            Button {
                UIPasteboard.general.string = "\(script.hook)\n\n\(script.caption)\n\n\(script.hashtags.joined(separator: " "))"
                copied = true
                DispatchQueue.main.asyncAfter(deadline: .now() + 2) { copied = false }
            } label: {
                Label(copied ? "Copié !" : "Copier le script", systemImage: copied ? "checkmark" : "doc.on.doc")
                    .font(.caption)
                    .frame(maxWidth: .infinity)
                    .padding(8)
                    .background(Color.purple.opacity(0.15))
                    .foregroundColor(.purple)
                    .cornerRadius(10)
            }
        }
        .padding(14)
        .background(Color(uiColor: .secondarySystemBackground))
        .cornerRadius(14)
    }
}

struct ShareSheet: UIViewControllerRepresentable {
    let items: [Any]
    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: items, applicationActivities: nil)
    }
    func updateUIViewController(_ uiViewController: UIActivityViewController, context: Context) {}
}

// MARK: — Options de variation

private let outfitOptions = ["Gym leggings & sports bra", "Black elegant dress", "Jeans & white crop top", "Luxury streetwear", "Boho summer dress", "Co-ord pastel set"]
private let settingOptions = ["Modern apartment", "Rooftop city view", "Luxury hotel room", "Beach golden hour", "Urban street", "White studio"]
private let lightingOptions = ["Golden hour sunlight", "Studio ring light", "Blue hour twilight", "Soft window light", "Neon night lights", "Candlelight"]
private let angleOptions = ["Face caméra (0°)", "3/4 droite (45°)", "3/4 gauche (45°)", "Profil droit (90°)", "Légèrement baissé", "Légèrement relevé"]
