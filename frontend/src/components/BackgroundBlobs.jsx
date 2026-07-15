export default function BackgroundBlobs() {
  return (
    <div className="fixed inset-0 overflow-hidden -z-10 pointer-events-none">
      <div className="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] bg-sage/20 rounded-full blur-[120px] animate-[drift1_60s_ease-in-out_infinite]" />
      <div className="absolute bottom-[-15%] right-[-10%] w-[600px] h-[600px] bg-[#E8C9A0]/25 rounded-full blur-[140px] animate-[drift2_70s_ease-in-out_infinite]" />
    </div>
  );
}