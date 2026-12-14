// Combine and shuffle two arrays
const asset = (name) => `${process.env.PUBLIC_URL}/assets/${name}`;

const shuffle = () => {
  const assets = [
    { image: asset('css.png') },
    { image: asset('html5.png') },
    { image: asset('jquery.png') },
    { image: asset('js.png') },
    { image: asset('next.png') },
    { image: asset('node.png') },
    { image: asset('react.png') },
    { image: asset('ts.png') },
  ];
  return [...assets, ...assets]
    .sort(() => Math.random() - 0.5)
    .map((card) => ({ ...card, id: Math.random() }));
};

export default shuffle;
