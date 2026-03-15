"use client";

import { useState } from "react";
import axios from "axios";
import { Loader2, Download, Video, Sparkles } from "lucide-react";

export default function Home() {
  const [prompt, setPrompt] = useState("");
  const [tone, setTone] = useState("documentary");
  const [theme, setTheme] = useState("Dark Documentary");
  const [animation, setAnimation] = useState("Ken Burns");
  
  const [status, setStatus] = useState("idle");
  const [jobId, setJobId] = useState("");
  const [progress, setProgress] = useState(0);
  const [downloadUrl, setDownloadUrl] = useState("");
  const [statusText, setStatusText] = useState("");

  const handleGenerate = async () => {
    if (!prompt) return;
    setStatus("processing");
    setProgress(10);
    setStatusText("Initializing video generation...");
    
    try {
      const res = await axios.post("http://localhost:8000/api/generate", {
        prompt, tone, theme, animation
      });
      setJobId(res.data.job_id);
      pollStatus(res.data.job_id);
    } catch (err) {
      console.error(err);
      setStatus("error");
      setStatusText("Failed to start job. Ensure backend is running.");
    }
  };

  const pollStatus = async (id: string) => {
    const interval = setInterval(async () => {
      try {
        const res = await axios.get(`http://localhost:8000/api/job/${id}`);
        const data = res.data;
        
        if (data.status === "completed") {
          clearInterval(interval);
          setStatus("completed");
          setDownloadUrl(data.result?.download_url || "");
          setProgress(100);
          setStatusText("Video Generation Complete!");
        } else if (data.status === "failed") {
          clearInterval(interval);
          setStatus("error");
          setStatusText(`Error: ${data.error}`);
        } else {
          if (data.info && data.info.progress) {
            setProgress(data.info.progress);
          }
          if (data.status !== "pending") {
            setStatusText(data.status.replace("_", " "));
          }
        }
      } catch (err) {
        console.error("Polling error", err);
      }
    }, 3000);
  };

  return (
    <main className="min-h-screen p-8 md:p-24 flex flex-col items-center">
      <div className="w-full max-w-4xl space-y-8">
        <div className="text-center space-y-4">
          <h1 className="text-5xl font-bold flex items-center justify-center gap-3">
            <Video className="w-12 h-12 text-red-500" />
            AiVideoForge
          </h1>
          <p className="text-xl text-gray-400">Transform ideas into cinematic YouTube videos instantly.</p>
        </div>

        <div className="bg-surface p-8 rounded-2xl shadow-2xl border border-gray-800 space-y-6">
          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-300">Video Topic or Idea</label>
            <textarea
              className="w-full bg-black border border-gray-700 rounded-xl p-4 text-white focus:border-red-500 focus:ring-1 focus:ring-red-500 transition-all min-h-[120px]"
              placeholder="E.g., The mystery of the Bermuda Triangle, dramatic documentary style..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Voice Tone</label>
              <select 
                className="w-full bg-black border border-gray-700 rounded-lg p-3 text-white"
                value={tone}
                onChange={(e) => setTone(e.target.value)}
              >
                <option value="documentary">Documentary</option>
                <option value="thriller">Thriller</option>
                <option value="news">News Anchor</option>
              </select>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Visual Theme</label>
              <select 
                className="w-full bg-black border border-gray-700 rounded-lg p-3 text-white"
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
              >
                <option value="Dark Documentary">Dark Documentary</option>
                <option value="Thriller Red">Thriller Red</option>
                <option value="Nature Cinematic">Nature Cinematic</option>
                <option value="Minimal White">Minimal White</option>
              </select>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium text-gray-300">Animation Style</label>
              <select 
                className="w-full bg-black border border-gray-700 rounded-lg p-3 text-white"
                value={animation}
                onChange={(e) => setAnimation(e.target.value)}
              >
                <option value="Ken Burns">Ken Burns (Slow Zoom)</option>
                <option value="Static">Static</option>
                <option value="Parallax">Parallax</option>
              </select>
            </div>
          </div>

          <button
            onClick={handleGenerate}
            disabled={status === "processing" || !prompt}
            className="w-full bg-red-600 hover:bg-red-700 disabled:bg-red-900 disabled:cursor-not-allowed text-white font-bold py-4 rounded-xl transition-all flex items-center justify-center gap-2"
          >
            {status === "processing" ? (
              <><Loader2 className="w-5 h-5 animate-spin" /> Generating Video...</>
            ) : (
              <><Sparkles className="w-5 h-5" /> Generate Video</>
            )}
          </button>
        </div>

        {status !== "idle" && (
          <div className="bg-surface p-8 rounded-2xl shadow-xl border border-gray-800 space-y-4">
            <div className="flex justify-between items-center mb-2">
              <span className="text-sm font-medium text-gray-300 capitalize">{statusText}</span>
              <span className="text-sm font-bold text-red-500">{progress}%</span>
            </div>
            <div className="w-full bg-gray-800 rounded-full h-3">
              <div 
                className="bg-red-600 h-3 rounded-full transition-all duration-500" 
                style={{ width: `${progress}%` }}
              ></div>
            </div>

            {status === "completed" && downloadUrl && (
              <div className="mt-8 pt-6 border-t border-gray-800 text-center">
                <a 
                  href={downloadUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-2 bg-white text-black font-bold py-3 px-8 rounded-lg hover:bg-gray-200 transition-all"
                >
                  <Download className="w-5 h-5" /> Download MP4 Video
                </a>
              </div>
            )}
            
            {status === "error" && (
              <div className="mt-4 p-4 bg-red-900/50 border border-red-500/50 rounded-lg text-red-200">
                {statusText}
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  );
}
