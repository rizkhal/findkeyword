"use client";

import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { get_all } from "@/services/search-service";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import Spinner from "./spinner/spinner";

type JobSummary = {
    items: number;
    job_id: string;
    last_updated: string;
};

export default function JobList() {
    const [jobs, setJobs] = useState<JobSummary[]>([]);
    const [isLoading, setIsLoading] = useState(false);

    const navigate = useNavigate();

    useEffect(() => {
        fetchJobs();
    }, []);

    async function fetchJobs() {
        setIsLoading(true);
        try {
            const res = await get_all();
            setJobs(res);
        } finally {
            setIsLoading(false);
        }
    }

    function onSelectJob(job_id: string) {
        navigate(`/job/${job_id}`);
    }

    return (
        <div className="space-y-4">
            <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold">Job History</h2>
            </div>

            {isLoading && <Spinner />}

            {jobs.map((j) => (
                <Card
                    key={j.job_id}
                    className="cursor-pointer hover:bg-background/30 transition"
                    onClick={() => onSelectJob(j.job_id)}
                >
                    <div className="p-4 flex justify-between">
                        <div className="font-mono text-sm">{j.job_id.slice(0, 8)}...</div>
                        <div className="text-xs text-muted-foreground">
                            {j.items} items • {new Date(j.last_updated).toLocaleString()}
                        </div>
                    </div>
                </Card>
            ))}
        </div>
    );
}
