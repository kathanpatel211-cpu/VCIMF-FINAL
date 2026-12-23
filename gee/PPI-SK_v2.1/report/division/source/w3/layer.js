/* first pass clears, later ones draw over it with a fresh depth buffer */
export const layered=L=>{const m=L[0];if(L.length>1)m.over=L.slice(1);return[m]};
