import { AccessToken } from "livekit-server-sdk";
import { NextRequest, NextResponse } from "next/server";

export async function GET(req: NextRequest) {
  // const room = "bfsi-room";
  const room = `bfsi-room-${Math.random().toString(36).substring(7)}`;
  const identity = `user-${Math.random().toString(36).substring(7)}`;

  const apiKey = process.env.LIVEKIT_API_KEY;
  const apiSecret = process.env.LIVEKIT_API_SECRET;
  const wsUrl = process.env.LIVEKIT_URL;

  if (!apiKey || !apiSecret || !wsUrl) {
    return NextResponse.json({ error: "Server misconfigured" }, { status: 500 });
  }

  // Create a token for the user to join the room
  const at = new AccessToken(apiKey, apiSecret, { identity });
  
  // Grant permissions: subscribe to audio and publish mic
  at.addGrant({ 
    roomJoin: true, 
    room: room, 
    canPublish: true, 
    canSubscribe: true,
    canPublishData: true
  });

  return NextResponse.json({ 
    token: await at.toJwt(),
    url: wsUrl
  });
}
