// The pages planned in docs/gamer-tree.md. None is built yet, so the app only lists them.
const PLANNED_PAGES = [
  "Library Page",
  "Game Details Page",
  "Game Search Page",
  "Session Page",
  "Arcades Management Page",
  "Save Management Page",
  "Tools Page",
  "Configurations Page",
  "Configuration Details Page",
];

export function App() {
  return (
    <main>
      <h1>Gamer</h1>
      <p>The web app is a scaffold. These pages are planned:</p>
      <ul>
        {PLANNED_PAGES.map((pageName) => (
          <li key={pageName}>{pageName}</li>
        ))}
      </ul>
    </main>
  );
}
