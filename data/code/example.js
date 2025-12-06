export function sumArray(arr) {
  return arr.reduce((acc, n) => acc + n, 0);
}

export function filterEven(arr) {
  return arr.filter((n) => n % 2 === 0);
}
