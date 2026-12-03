const API = "/api";
let currentUser = null, cart = [], authMode = "login";
const $ = id => document.getElementById(id);
const money = n => new Intl.NumberFormat("id-ID",{style:"currency",currency:"IDR",maximumFractionDigits:0}).format(n);
function toast(msg){$("toast").textContent=msg;$("toast").classList.add("show");setTimeout(()=>$("toast").classList.remove("show"),2600)}
async function api(path, options={}) {
  const res = await fetch(API+path,{headers:{"Content-Type":"application/json"},...options});
  const data = await res.json();
  if(!res.ok) throw new Error(data.error || "Terjadi kesalahan");
  return data;
}
async function loadDashboard(){try{const d=await api("/dashboard");$("totalProducts").textContent=d.total_products;$("activeOrders").textContent=d.active_orders;$("revenue").textContent=money(d.revenue)}catch(e){console.error(e)}}
async function loadProducts(){
  try{const products=await api("/products");$("productGrid").innerHTML="";
    products.forEach(p=>{const price=p.sale_price&&p.is_flash_sale?p.sale_price:p.price;
      const el=document.createElement("article");el.className="product";
      el.innerHTML=`<div class="product-art">▣</div>${p.is_flash_sale?'<span class="badge">FLASH SALE</span>':'<span class="badge">PRODUK</span>'}<h3>${escapeHtml(p.name)}</h3><div class="price">${money(price)} ${p.sale_price?`<span class="old">${money(p.price)}</span>`:""}</div><div class="stock">Stok tersisa: ${p.stock}</div><button class="primary" ${p.stock<1?"disabled":""} data-id="${p.id}">Tambah ke keranjang</button>`;
      el.querySelector("button").addEventListener("click",()=>addCart(p.id,p.name,price));$("productGrid").appendChild(el);
    });
  }catch(e){toast(e.message)}
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function addCart(id,name,price){const found=cart.find(x=>x.product_id===id);if(found)found.quantity++;else cart.push({product_id:id,name,price,quantity:1});$("cartCount").textContent=cart.reduce((a,b)=>a+b.quantity,0);toast(name+" ditambahkan ke keranjang")}
function openAuth(mode){authMode=mode;$("authModal").classList.remove("hidden");$("tabLogin").classList.toggle("selected",mode==="login");$("tabRegister").classList.toggle("selected",mode==="register");$("authTitle").textContent=mode==="login"?"Masuk ke akun":"Buat akun baru";$("authSubmit").textContent=mode==="login"?"LOGIN":"REGISTER";$("nameWrap").classList.toggle("hidden",mode==="login");$("authFeedback").textContent=""}
$("loginOpen").onclick=()=>openAuth("login");$("closeModal").onclick=()=>$("authModal").classList.add("hidden");$("tabLogin").onclick=()=>openAuth("login");$("tabRegister").onclick=()=>openAuth("register");
$("authForm").onsubmit=async e=>{e.preventDefault();try{const body={email:$("email").value,password:$("password").value};if(authMode==="register")body.name=$("name").value;const d=await api(authMode==="login"?"/login":"/register",{method:"POST",body:JSON.stringify(body)});if(authMode==="login"){currentUser=d.user;$("userLabel").textContent=currentUser.name;$("authModal").classList.add("hidden");toast("Login berhasil");loadOrders()}else{toast("Registrasi berhasil. Silakan login.");openAuth("login")}}catch(err){$("authFeedback").textContent=err.message}};
$("logout").onclick=()=>{currentUser=null;$("userLabel").textContent="Pengunjung";$("orderMessage").textContent="Login untuk melihat riwayat pesanan.";toast("Anda telah keluar")};
$("cartBtn").onclick=async()=>{if(!cart.length)return toast("Keranjang masih kosong");if(!currentUser){openAuth("login");return toast("Silakan login sebelum checkout")}try{const d=await api("/orders",{method:"POST",body:JSON.stringify({user_id:currentUser.id,items:cart.map(x=>({product_id:x.product_id,quantity:x.quantity}))})});cart=[];$("cartCount").textContent="0";toast("Pesanan #"+d.order_id+" berhasil dibuat");loadDashboard();loadProducts();loadOrders()}catch(e){toast(e.message)}};
async function loadOrders(){if(!currentUser)return;try{const orders=await api("/orders/"+currentUser.id);$("orderMessage").textContent=orders.length?"Riwayat pesanan Anda":"Belum ada pesanan."; $("orderList").innerHTML=orders.map(o=>`<p>Pesanan #${o.id} — ${money(o.total)} — ${escapeHtml(o.status)}</p>`).join("")}catch(e){toast(e.message)}}
$("search").addEventListener("input",e=>{const q=e.target.value.toLowerCase();document.querySelectorAll(".product").forEach(p=>p.classList.toggle("hidden",!p.textContent.toLowerCase().includes(q)))});
loadDashboard();loadProducts();
