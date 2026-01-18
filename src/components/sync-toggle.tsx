import { useEffect, useRef } from "react";
import { RefreshCcwIcon } from "lucide-react";
import { toast } from "sonner";

import { cn } from "@/lib/utils";
import Spinner from "./spinner/spinner";
import { useKeywordProfiles } from "@/hooks/use-keyword-profiles";

interface IProps {
    onForceRefresh: () => void;
    isLoading: boolean;
}

export default function SyncToggle({ onForceRefresh, isLoading }: IProps) {
    const { activeProfile } = useKeywordProfiles();
    const toastIdRef = useRef<string | number | null>(null);
    const prevLoadingRef = useRef(isLoading);

    useEffect(() => {
        if (!prevLoadingRef.current && isLoading) {
            toastIdRef.current = toast.loading("Force sync from all platform..");
        }

        if (prevLoadingRef.current && !isLoading) {
            toast.success("Sync complete!", { id: toastIdRef.current! });
            toastIdRef.current = null;
        }

        prevLoadingRef.current = isLoading;
    }, [isLoading]);

    return (
        <button
            disabled={!activeProfile || isLoading}
            onClick={onForceRefresh}
            className={cn(
                "px-3 py-2 border border-dashed border-primary/20 rounded-lg hover:bg-primary/10 transition font-mono text-sm disabled:opacity-50"
            )}
        >
            {isLoading ? <Spinner /> : <RefreshCcwIcon className={cn("inline-block w-4 h-4 mr-1")} />}
        </button>
    );
}
