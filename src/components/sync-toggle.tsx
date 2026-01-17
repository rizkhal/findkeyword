import { RefreshCcwIcon } from "lucide-react";

import { cn } from "@/lib/utils";
import { useKeywordProfiles } from "@/hooks/use-keyword-profile";

interface IProps { onForceRefresh: () => void, isLoading: boolean }

export default function SyncToggle({ onForceRefresh, isLoading }: IProps) {
    const { activeProfile } = useKeywordProfiles();

    return <button
        disabled={!activeProfile || isLoading}
        onClick={onForceRefresh}
        className={cn("px-3 py-2 border border-dashed border-primary/20 rounded-lg hover:bg-primary/10 transition font-mono text-sm disabled:opacity-50")}
    >
        <RefreshCcwIcon className={cn("inline-block w-4 h-4 mr-1", isLoading && 'animate-spin')} />
    </button>
}