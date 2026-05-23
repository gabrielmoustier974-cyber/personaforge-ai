import SwiftUI

struct ContentView: View {
    @StateObject private var storage = StorageService.shared
    @State private var selectedTab = 0

    var body: some View {
        TabView(selection: $selectedTab) {
            HomeView()
                .tabItem { Label("Accueil", systemImage: "house.fill") }
                .tag(0)

            PersonaListView()
                .tabItem { Label("Personas", systemImage: "person.2.fill") }
                .tag(1)

            GenerateView()
                .tabItem { Label("Générer", systemImage: "wand.and.stars") }
                .tag(2)

            SettingsView()
                .tabItem { Label("Réglages", systemImage: "gearshape.fill") }
                .tag(3)
        }
        .accentColor(.purple)
        .preferredColorScheme(.dark)
    }
}
