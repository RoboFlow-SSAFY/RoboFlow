import { useEffect, useRef } from "react";

/**
 * props:
 * - signalUrl: "http://192.168.30.70:7000/offer" (파이 IP 맞춰줘)
 * - iceServers: STUN 목록(동일 LAN이면 생략 가능)
 */
export default function WebRtcTile({ title="Camera", signalUrl, height=220, iceServers=[] }) {
  const videoRef = useRef(null);

  useEffect(() => {
    let pc;
    const start = async () => {
      pc = new RTCPeerConnection({ iceServers });
      pc.ontrack = (e) => {
        if (videoRef.current) videoRef.current.srcObject = e.streams[0];
      };

      // 수신만 하면 되므로 더미 데이터채널 하나 만들어 NAT hole-punching 안정화
      pc.createDataChannel("noop");

      const offer = await pc.createOffer({ offerToReceiveVideo: true });
      await pc.setLocalDescription(offer);

      const res = await fetch(signalUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sdp: pc.localDescription.sdp, type: pc.localDescription.type }),
      });
      const answer = await res.json();
      await pc.setRemoteDescription(answer);
    };

    start().catch(console.error);
    return () => pc && pc.close();
  }, [signalUrl, iceServers]);

  return (
    <div>
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        style={{ width: "100%", height, objectFit: "cover", borderRadius: 12 }}
        className="ring-1 ring-slate-800"
      />
      <div className="mt-2 text-xs text-slate-400">{title}</div>
    </div>
  );
}
