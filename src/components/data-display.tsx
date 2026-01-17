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

        <a
          href={data.url}
          target='blank'
          className="p-2 rounded border bg-background"
        >
          <ExternalLinkIcon className="w-4 h-4 text-muted-foreground" />
        </a>
      </div>

      {/* Content */}
      {isXPlatform ? (
        <>
          <p className="text-sm font-medium text-muted-foreground mb-2">
            @{data.uploader.replace("@", "")}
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
          <img
            src={data.thumbnail}
            alt={data.title}
            className="w-full h-auto object-cover rounded-md bg-muted shrink-0"
            loading="lazy"
          />

          <p className="text-sm font-medium text-muted-foreground my-2">
            {data.uploader}
          </p>

          <h3 className="text-sm font-semibold text-foreground mb-3">
            {data.title}
          </h3>

          <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground border-t pt-3">
            <span className="font-medium">
              👁 {data.view_count}
            </span>
            <span>⏱ {data.duration}</span>
          </div>
        </>
      )}
    </div>
  )
}
