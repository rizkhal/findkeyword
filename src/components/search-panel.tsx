"use client"

import type React from "react"
import { useState } from "react"
import { SearchIcon, Settings2Icon } from "lucide-react"

import { cn } from "@/lib/utils"

interface SearchPanelProps {
  onSearch: (query: string, platform: string) => void
}

export default function SearchPanel({ onSearch }: SearchPanelProps) {
  const [query, setQuery] = useState("")
  const [selectedPlatform, setSelectedPlatform] = useState("x")

  const platforms = [
    { id: "x", label: "Twitter", icon: "𝕏" },
    { id: "youtube", label: "YouTube", icon: "▶" },
  ]

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (query.trim()) {
      onSearch(query, selectedPlatform)
    }
  }

  return (
    <div className="w-full p-6 border border-dashed border-primary/30 rounded-lg bg-card">
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Search input */}
        <div className="space-y-2">
          <label className="text-sm font-medium flex items-center gap-2">
            <SearchIcon className="w-4 h-4" />
            Query
          </label>

          <div className="relative">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground pointer-events-none" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter search keyword"
              className="w-full pl-9 pr-3 py-2 text-sm rounded-md border bg-background focus:outline-none focus:ring-1 focus:ring-ring"
            />
          </div>
        </div>

        {/* Platform selection */}
        <div className="space-y-2">
          <label className="text-sm font-medium flex items-center gap-2">
            <Settings2Icon className="w-4 h-4" />
            Platform
          </label>

          <div className="grid grid-cols-2 gap-2">
            {platforms.map((platform) => (
              <button
                key={platform.id}
                type="button"
                onClick={() => setSelectedPlatform(platform.id)}
                className={cn(
                  "flex items-center justify-center gap-2 px-3 py-2 rounded-md text-sm border",
                  selectedPlatform === platform.id
                    ? "bg-primary text-primary-foreground"
                    : "bg-background"
                )}
              >
                <span>{platform.icon}</span>
                <span>{platform.label}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Submit */}
        <button
          type="submit"
          disabled={!query.trim()}
          className="w-full py-2 rounded-md text-sm font-medium bg-primary text-primary-foreground disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Search
        </button>
      </form>
    </div>
  )
}
