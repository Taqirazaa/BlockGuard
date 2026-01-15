"use client";

import { useState, useRef } from "react";
import { Upload, X, FileText, CheckCircle, AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { apiService } from "@/services/api";
import { cn } from "@/lib/utils";
import toast from "react-hot-toast";

interface ContractUploadProps {
    onUploadComplete: (uploadId: string, filename: string) => void;
    onUploadContent: (content: string) => void;
    onClear: () => void;
    disabled?: boolean;
}

export function ContractUpload({ onUploadComplete, onUploadContent, onClear, disabled }: ContractUploadProps) {
    const [file, setFile] = useState<File | null>(null);
    const [uploading, setUploading] = useState(false);
    const [uploadId, setUploadId] = useState<string | null>(null);
    const [preview, setPreview] = useState<string>("");
    const [progress, setProgress] = useState(0);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const selectedFile = e.target.files?.[0];
        if (!selectedFile) return;

        // Client-side validation
        if (!selectedFile.name.endsWith(".sol")) {
            toast.error("Only .sol files are accepted.");
            return;
        }
        if (selectedFile.size > 200 * 1024) {
            toast.error("File size must be less than 200KB.");
            return;
        }

        setFile(selectedFile);
        setUploadId(null);
        setPreview("");
        setProgress(0);
        setUploading(true);

        try {
            // Simulate progress for UX
            const progressInterval = setInterval(() => {
                setProgress((prev) => Math.min(prev + 10, 90));
            }, 100);

            const result = await apiService.uploadContractFile(selectedFile);

            clearInterval(progressInterval);
            setProgress(100);

            setUploadId(result.upload_id);
            setPreview(result.preview);
            onUploadComplete(result.upload_id, selectedFile.name);

            if (result.content) {
                onUploadContent(result.content);
            }

            toast.success(`Uploaded: ${selectedFile.name}`);

        } catch (error: any) {
            toast.error(error.message || "Upload failed");
            handleRemove();
        } finally {
            setUploading(false);
        }
    };

    const handleRemove = async () => {
        if (uploadId) {
            try {
                await apiService.deleteUploadedContract(uploadId);
                toast.success("File removed");
            } catch (e) {
                console.error("Cleanup failed", e);
            }
        }
        setFile(null);
        setUploadId(null);
        setPreview("");
        setProgress(0);
        if (fileInputRef.current) fileInputRef.current.value = "";
        onClear();
    };

    return (
        <div className="w-full mb-6">
            <input
                type="file"
                ref={fileInputRef}
                onChange={handleFileSelect}
                accept=".sol"
                className="hidden"
                disabled={disabled || uploading}
            />

            {!file ? (
                <div
                    onClick={() => !disabled && fileInputRef.current?.click()}
                    className={cn(
                        "border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-lg p-6 flex flex-col items-center justify-center cursor-pointer transition-colors hover:bg-slate-50 dark:hover:bg-slate-900",
                        disabled && "opacity-50 cursor-not-allowed"
                    )}
                >
                    <Upload className="h-8 w-8 text-slate-400 mb-2" />
                    <p className="text-sm font-medium text-slate-700 dark:text-slate-300">
                        Click to upload .sol file
                    </p>
                    <p className="text-xs text-slate-500 mt-1">
                        Max 200KB. Takes priority over text input.
                    </p>
                </div>
            ) : (
                <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg overflow-hidden">
                    {/* File Header */}
                    <div className="flex items-center justify-between p-3 bg-slate-50 dark:bg-slate-800/50 border-b border-slate-100 dark:border-slate-800">
                        <div className="flex items-center gap-3 overflow-hidden">
                            <div className="bg-blue-100 dark:bg-blue-900/30 p-2 rounded">
                                <FileText className="h-5 w-5 text-blue-600 dark:text-blue-400" />
                            </div>
                            <div className="flex flex-col min-w-0">
                                <span className="text-sm font-medium truncate text-slate-900 dark:text-slate-100">
                                    {file.name}
                                </span>
                                <span className="text-xs text-slate-500">
                                    {(file.size / 1024).toFixed(1)} KB
                                </span>
                            </div>
                        </div>

                        <Button
                            variant="ghost"
                            size="icon"
                            className="h-8 w-8 text-slate-500 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20"
                            onClick={handleRemove}
                            disabled={uploading}
                        >
                            <X className="h-4 w-4" />
                        </Button>
                    </div>

                    {/* Progress / Status */}
                    <div className="p-3">
                        {uploading ? (
                            <div className="space-y-2">
                                <div className="flex justify-between text-xs text-slate-500">
                                    <span>Uploading...</span>
                                    <span>{progress}%</span>
                                </div>
                                <div className="h-1.5 w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                                    <div
                                        className="h-full bg-blue-500 transition-all duration-300"
                                        style={{ width: `${progress}%` }}
                                    />
                                </div>
                            </div>
                        ) : uploadId ? (
                            <div className="flex items-center gap-2 text-green-600 dark:text-green-400 text-xs font-medium">
                                <CheckCircle className="h-3.5 w-3.5" />
                                <span>Ready for audit</span>
                            </div>
                        ) : (
                            <div className="flex items-center gap-2 text-red-500 text-xs font-medium">
                                <AlertCircle className="h-3.5 w-3.5" />
                                <span>Upload failed</span>
                            </div>
                        )}

                        {/* Preview Code snippet */}
                        {preview && (
                            <div className="mt-3 relative">
                                <div className="absolute top-0 left-0 text-[10px] text-slate-400 bg-slate-100 dark:bg-slate-800 px-1.5 py-0.5 rounded-br">
                                    PREVIEW
                                </div>
                                <pre className="text-[10px] font-mono text-slate-600 dark:text-slate-400 bg-slate-50 dark:bg-black/20 p-3 pt-5 rounded border border-slate-100 dark:border-slate-800 overflow-x-auto max-h-24">
                                    {preview}...
                                </pre>
                            </div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
