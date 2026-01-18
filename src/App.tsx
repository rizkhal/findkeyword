import "./index.css";

import { Toaster } from 'sonner';

import { OsintDashboard } from "./components/osint-dashboard";
import { KeywordProfilesProvider } from "./context/keyword-profiles-context";

export function App() {
  return <>
    <KeywordProfilesProvider>
      <OsintDashboard />

      <Toaster theme={'system'} toastOptions={{
        style: {
          borderRadius: 0
        }
      }} />
    </KeywordProfilesProvider>
  </>;
}

export default App;
