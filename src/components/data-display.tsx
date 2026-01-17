"use client"

import { format } from "date-fns"
import { ExternalLinkIcon, TrendingUp } from "lucide-react"
import { cn } from "@/lib/utils"

interface DataDisplayProps {
  data: any
  platform: string
}

export default function DataDisplay({ data, platform }: DataDisplayProps) {
  const isXPlatform = platform === "x"

  return (
    <div className="p-5 rounded-lg border bg-card">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-2">
          <div
            className={cn(
              "px-3 py-1 rounded text-xs font-medium uppercase tracking-wide border",
              isXPlatform
                ? "bg-primary/10 text-primary border-primary/30"
                : "bg-accent/10 text-accent border-accent/30"
            )}
          >
            {data.source}
          </div>
        </div>

        <button
          type="button"
          className="p-2 rounded border bg-background"
        >
          <ExternalLinkIcon className="w-4 h-4 text-muted-foreground" />
        </button>
      </div>

      {/* Content */}
      {isXPlatform ? (
        <>
          <p className="text-sm font-medium text-muted-foreground mb-2">
            @{data.author.replace("@", "")}
          </p>

          <p className="text-sm text-foreground leading-relaxed mb-4">
            {data.content}
          </p>

          <div className="flex items-center justify-between text-xs text-muted-foreground border-t pt-3">
            <span>
              {format(new Date(data.timestamp), "MMM dd, HH:mm")}
            </span>

            <span className="flex items-center gap-1 font-medium">
              <TrendingUp className="w-3 h-3" />
              {data.engagement.toLocaleString()}
            </span>
          </div>
        </>
      ) : (
        <>
          <p className="text-sm font-medium text-muted-foreground mb-2">
            {data.author}
          </p>

          <h3 className="text-sm font-semibold text-foreground mb-3">
            {data.title}
          </h3>

          <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground border-t pt-3">
            <span className="font-medium">
              👁 {data.views.toLocaleString()}
            </span>
            <span>⏱ {data.duration}</span>
            <span>
              {format(new Date(data.timestamp), "MMM dd, yyyy")}
            </span>
          </div>
        </>
      )}
    </div>
  )
}
