"use client";

import { useEffect, useState } from "react";
import { 
  LiveKitRoom, 
  BarVisualizer, 
  DisconnectButton, 
  RoomAudioRenderer,
  VoiceAssistantControlBar,
  useLocalParticipant,
  useTranscriptions,
} from "@livekit/components-react";
import { Mic, PhoneCall, PhoneOff, MessageSquare, User, Bot } from "lucide-react";
import "@livekit/components-styles";

export default function BFSIFrontend() {
  const [token, setToken] = useState("");
  const [roomUrl, setRoomUrl] = useState("");
  const [status, setStatus] = useState("idle"); // idle, connecting, active

  const handleCall = async () => {
    setStatus("connecting");
    try {
      const response = await fetch("/api/token");
      const { token, url } = await response.json();
      setToken(token);
      setRoomUrl(url); 
      setStatus("active");
    } catch (err) {
      console.error(err);
      setStatus("idle");
    }
  };

  return (
    <main className="min-h-screen bg-[#0a0a0b] text-white font-sans selection:bg-blue-500">
      <div className="max-w-4xl mx-auto px-6 py-12">
        <header className="flex items-center justify-between mb-12">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-blue-600 rounded-xl shadow-lg ring-4 ring-blue-600/20">
              <PhoneCall className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight">Banking Assistant</h1>
              <p className="text-gray-400 text-sm font-medium">BFSI Priority Service</p>
            </div>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 bg-gray-900 rounded-full border border-gray-800">
            <span className={`w-2 h-2 rounded-full ${status === 'active' ? 'bg-green-500 animate-pulse' : 'bg-gray-600'}`} />
            <span className="text-xs font-semibold uppercase tracking-wider text-gray-300">
              {status === 'active' ? 'Live Session' : 'Ready'}
            </span>
          </div>
        </header>

        {status === "idle" ? (
          <div className="flex flex-col items-center justify-center py-20 bg-gray-900/40 rounded-3xl border border-gray-800 backdrop-blur-sm shadow-2xl">
            <h2 className="text-3xl font-bold mb-4 text-center">Hello, how can I help?</h2>
            <p className="text-gray-400 mb-10 text-lg max-w-sm text-center px-4 leading-relaxed">
              Press the button below to start a secure voice conversation with our priority banking agent.
            </p>
            <button
              onClick={handleCall}
              className="group flex items-center gap-4 bg-white text-black px-12 py-5 rounded-full font-bold text-lg hover:scale-105 active:scale-95 transition-all shadow-xl hover:shadow-white/10"
            >
              <PhoneCall className="w-6 h-6 group-hover:animate-bounce" />
              Call Agent
            </button>
          </div>
        ) : (
          <LiveKitRoom
            token={token}
            serverUrl={roomUrl}
            connect={true}
            audio={true}
            video={false}
            onDisconnected={() => setStatus("idle")}
          >
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
              {/* Voice Visualizer Card */}
              <div className="bg-gray-900/60 p-8 rounded-3xl border border-gray-800 flex flex-col items-center justify-center min-h-[300px] shadow-inner">
                <BarVisualizer barCount={15} className="w-full h-40" />
                <div className="mt-8 text-center">
                  <p className="text-xl font-bold text-blue-400">Agent Listening...</p>
                  <p className="text-gray-500 text-sm mt-2">Speak now to the agent</p>
                </div>
              </div>

              {/* Transcription Card */}
              <div className="bg-gray-900/60 p-8 rounded-3xl border border-gray-800 flex flex-col max-h-[400px] shadow-inner">
                <div className="flex items-center gap-2 mb-4 text-blue-400 font-bold uppercase text-xs tracking-widest">
                  <MessageSquare className="w-4 h-4" />
                  Live Transcript
                </div>
                <div className="flex-1 overflow-y-auto space-y-4 pr-2 custom-scrollbar">
                   <TranscriptionViewer />
                </div>
              </div>
            </div>

            <RoomAudioRenderer />
            
            <div className="mt-12 flex justify-center">
              <DisconnectButton className="flex items-center gap-4 bg-red-600 hover:bg-red-700 text-white px-10 py-4 rounded-full font-bold shadow-xl transition-all hover:scale-105 active:scale-95">
                <PhoneOff className="w-5 h-5" />
                End Call
              </DisconnectButton>
            </div>
          </LiveKitRoom>
        )}

        <footer className="mt-20 text-center text-gray-600 text-xs font-medium uppercase tracking-widest">
          &copy; 2026 BFSI AI Priority Banking • Secure Voice Link
        </footer>
      </div>
    </main>
  );
}

function TranscriptionViewer() {
  const transcriptions = useTranscriptions();
  const { localParticipant } = useLocalParticipant();
  
  return (
    <div className="flex flex-col gap-3">
      {transcriptions.map((transcription: any) => {
        const isAgent = transcription.participantInfo.identity !== localParticipant.identity;
        return (
          <div 
            key={transcription.streamInfo.id} 
            className={`flex flex-col p-3 rounded-2xl ${
              isAgent 
                ? "bg-blue-600/10 border border-blue-600/20" 
                : "bg-gray-800/40 border border-gray-700/30"
            }`}
          >
            <div className="flex items-center gap-2 mb-1">
              {isAgent ? (
                <Bot className="w-3 h-3 text-blue-400" />
              ) : (
                <User className="w-3 h-3 text-gray-400" />
              )}
              <span className={`text-[10px] uppercase font-bold tracking-tighter ${
                isAgent ? "text-blue-400" : "text-gray-400"
              }`}>
                {isAgent ? "Banking Agent" : "You"}
              </span>
            </div>
            <p className="text-sm text-gray-200 leading-relaxed">
              {transcription.text}
            </p>
          </div>
        );
      })}
      {transcriptions.length === 0 && (
        <div className="text-center py-10">
          <p className="text-gray-600 text-xs italic">Waiting for conversation...</p>
        </div>
      )}
    </div>
  );
}
