"use client"

import { useState } from "react"
import SearchPanel from "@/components/search-panel"
import DataDisplay from "@/components/data-display"
import { TerminalIcon, ZapIcon, MonitorIcon } from "lucide-react"
import BeepAnimation from "./beep-animation"
import fetcher from "@/lib/fetcher"

type OsintDashboardProps = {}

export function OsintDashboard({ }: OsintDashboardProps) {
  const [searchQuery, setSearchQuery] = useState("")
  const [platform, setPlatform] = useState("x")
  const [results, setResults] = useState<any[]>([])
  const [loading, setLoading] = useState(false)

  const handleSearch = async (query: string, selectedPlatform: string) => {
    if (!query.trim()) return

    setLoading(true)

    try {
      const res = await fetcher.post("/api/youtube/search", {
        query,
        max_results: 50,
      })

      // asumsi response backend:
      setResults(res.videos ?? [])
    } catch (err: any) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-background text-foreground overflow-hidden">
      {/* CHANGE: Enhanced background with scanline overlay */}
      <div className="fixed inset-0 z-0">
        <div className="absolute inset-0 opacity-40 pointer-events-none">
          <div className="absolute inset-0 bg-linear-to-t from-background via-transparent to-transparent"></div>
        </div>
        <div className="scanline-overlay"></div>
      </div>

      <div className="relative z-10">
        {/* Header with enhanced animations */}
        <header className="border-b border-b-primary-foreground sticky top-0 z-20">
          <div className="max-w-7xl mx-auto px-4 py-8">
            <div className="flex items-center gap-3 mb-3">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded border-2 border-primary neon-glow flex items-center justify-center">
                  <ZapIcon className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <h1 className="text-4xl font-black tracking-tighter text-primary">OSINT SCANNER</h1>
                  <p className="text-xs text-primary/70 font-mono tracking-widest uppercase">Intelligence System</p>
                </div>
              </div>
            </div>
            <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono border-t border-primary/20 pt-3">
              <MonitorIcon className="w-3 h-3" />
              <span>Multi-Platform Monitoring</span>
              <BeepAnimation />
              <span>LIVE</span>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 py-8 flex flex-col gap-4">
          {/* Search Panel */}
          <SearchPanel onSearch={handleSearch} />

          {/* Results Status with animations */}
          {searchQuery && (
            <div className="mt-8 mb-6 p-4 glow-border rounded-lg bg-primary/5 border-primary/30 card-entrance">
              <div className="flex items-center gap-3 text-sm text-primary font-mono">
                <TerminalIcon className="w-4 h-4" />
                <span>QUERY: {searchQuery.toUpperCase()}</span>
                <span className="text-accent">→</span>
                <span>PLATFORM: {platform.toUpperCase()}</span>
                {loading && (
                  <>
                    <span className="text-accent">→</span>
                    <span className="text-secondary">SCANNING...</span>
                  </>
                )}
              </div>
            </div>
          )}

          {/* Data Display Grid with staggered animations */}
          <div className="grid grid-cols-1 gap-6">
            {loading ? (
              <div className="col-span-full flex items-center justify-center py-32">
                <div className="flex flex-col items-center gap-6">
                  {/* CHANGE: Simplified loading spinner */}
                  <div className="relative w-12 h-12">
                    <div className="absolute inset-0 border-2 border-primary rounded-full animate-spin neon-glow"></div>
                    <div
                      className="absolute inset-3 border-2 border-secondary rounded-full animate-spin neon-glow-magenta"
                    ></div>
                  </div>
                  <div className="text-center space-y-2">
                    <p className="text-primary font-mono text-sm font-bold">SCANNING...</p>
                    <p className="text-xs text-muted-foreground font-mono">Extracting data</p>
                  </div>
                </div>
              </div>
            ) : results.length > 0 ? (
              results.map((result, idx) => (
                <div key={result.id} className="card-entrance">
                  <DataDisplay data={result} platform={'youtube'} />
                </div>
              ))
            ) : (
              <div className="col-span-full flex items-center justify-center py-32 border border-dashed border-primary/30 rounded-lg">
                <div className="text-center space-y-3">
                  <div className="flex justify-center mb-4">
                    {/*  */}
                  </div>
                  <p className="text-muted-foreground font-mono font-bold">TIDAK ADA DATA UNTUK DITAMPILKAN</p>
                  <p className="text-xs text-muted-foreground">
                    Masukkan kata kunci dan pilih platform untuk mencari
                  </p>
                </div>
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  )
}
