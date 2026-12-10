interface Props {
  size?: number;
  color?: string;
}

export const Logo = (props: Props) => {
  const { size = 30 } = props;
  return (
    <img
      src="/capco-logo-white.png"
      alt="Capco BI"
      style={{
        height: size,
        width: 'auto',
        filter: 'brightness(0) invert(1)',
      }}
    />
  );
};
