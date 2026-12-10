import Image from 'next/image';

export default function LogoBar() {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
      <Image
        src="/capco-logo-white.png"
        alt="Capco BI"
        width={120}
        height={30}
        style={{ objectFit: 'contain' }}
      />
      <span
        style={{
          fontSize: '16px',
          fontWeight: 600,
          letterSpacing: '0.5px',
          color: 'var(--gray-9, #fff)',
        }}
      >
        BUSINESS INTELLIGENCE
      </span>
    </div>
  );
}
