"use client";

import { InboxIcon, MonitorIcon, TwitterIcon } from "lucide-react";
import {
    Card,
    CardHeader,
    CardContent,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";
import BeepAnimation from "./beep-animation";
import { useQuery } from '@/hooks/use-query'
import { useEffect } from "react";
import Spinner from "./spinner/spinner";

type YoutubeVideo = {
    id: string;
    title: string;
    uploader: string;
    view_count: number;
    thumbnail: string;
    url: string;
    duration: number;
};

type XPost = {
    id: number;
    name: string;
    username: string;
    text: string;
    created_at: string;
    metrics: {
        likes: number;
        replies: number;
        retweets: number;
    };
};

type SearchResult =
    | {
        source: "youtube";
        cached: boolean;
        query: string;
        data: {
            query: string;
            results_count: number;
            searched_at: string;
            videos: YoutubeVideo[];
        };
    }
    | {
        source: "x";
        query: string;
        cached: boolean;
        data: XPost[];
    };

interface IProps {
    results: SearchResult[];
    isLoading: boolean;
}

export function SearchResultsList({ results, isLoading }: IProps) {
    const { query } = useQuery();
    const sourceParam = query.get("source") ?? "all";

    if (isLoading) {
        return (
            <div className="p-6 border flex justify-center items-center gap-2 border-primary/20 bg-background/40 text-muted-foreground">
                <Spinner />
                <span>Loading results...</span>
            </div>
        );
    }

    if (!results || results.length === 0) {
        return (
            <div className="p-6 border flex flex-col gap-2 items-center justify-center border-primary/20 bg-background/40 text-muted-foreground">
                <InboxIcon size={28} />
                <span>No results yet. Try running a search.</span>
            </div>
        );
    }

    // filter dulu berdasarkan ?source=
    const filtered = results.filter((r) => {
        if (sourceParam === "all") return true;
        return r.source === sourceParam;
    });

    // sort: x first, youtube later
    const sorted = [...filtered].sort((a, b) => {
        if (a.source === b.source) return 0;
        if (a.source === "x") return -1;
        return 1;
    });

    return (
        <div className="space-y-6">
            {sorted.map((r, idx) => (
                <Card
                    key={idx}
                    className="border-primary/20 bg-background/20 shadow-none rounded-none"
                >
                    <CardHeader className="flex flex-col w-full md:flex-row md:items-center md:justify-between gap-2">
                        <div className="flex items-center gap-2 w-full">
                            {r.source === "x" ? <TwitterIcon /> : <MonitorIcon />}
                            QUERY: {r.query}
                        </div>

                        {r.cached ? (
                            <div className="font-mono text-sm flex flex-row items-center gap-2">
                                <BeepAnimation variant="yellow" />
                                <span>Cached</span>
                            </div>
                        ) : null}
                    </CardHeader>

                    <CardContent className="space-y-4">
                        {r.source === "x" ? (
                            <div className="space-y-3">
                                {r.data.map((p) => (
                                    <div
                                        key={p.id}
                                        className="border border-primary/20 p-4 bg-background/20 hover:bg-background/30 transition"
                                    >
                                        <div className="flex items-center justify-between">
                                            <div className="font-semibold">{p.name}</div>
                                            <div className="text-xs font-mono text-muted-foreground">
                                                @{p.username}
                                            </div>
                                        </div>

                                        <div className="mt-2 text-sm leading-relaxed">{p.text}</div>

                                        <Separator className="my-3" />

                                        <div className="flex items-center justify-between text-xs text-muted-foreground">
                                            <span>{p.created_at}</span>
                                            <span className="flex gap-3">
                                                <span>❤️ {p.metrics.likes}</span>
                                                <span>💬 {p.metrics.replies}</span>
                                                <span>🔁 {p.metrics.retweets}</span>
                                            </span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {r.data.videos.map((v) => (
                                    <div
                                        key={v.id}
                                        className="flex gap-3 border border-primary/10 p-3 bg-background/20 hover:bg-background/30 transition"
                                    >
                                        <img
                                            src={v.thumbnail}
                                            alt={v.title}
                                            className="w-32 h-20 object-cover"
                                        />

                                        <div className="flex flex-col justify-between w-full">
                                            <div>
                                                <a
                                                    href={v.url}
                                                    target="_blank"
                                                    rel="noreferrer"
                                                    className="font-semibold text-sm hover:underline"
                                                >
                                                    {v.title}
                                                </a>
                                                <div className="text-xs text-muted-foreground mt-1">
                                                    {v.uploader} • {v.view_count.toLocaleString()} views
                                                </div>
                                            </div>

                                            <div className="flex items-center justify-between">
                                                <span className="text-xs font-mono text-muted-foreground">
                                                    {Math.floor(v.duration / 60)}:
                                                    {(v.duration % 60).toString().padStart(2, "0")} min
                                                </span>

                                                <Button
                                                    size="sm"
                                                    variant="outline"
                                                    onClick={() => window.open(v.url, "_blank")}
                                                >
                                                    Open
                                                </Button>
                                            </div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </CardContent>
                </Card>
            ))}
        </div>
    );
}
