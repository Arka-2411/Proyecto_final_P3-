// --- REFERENCIAS GLOBALES ---
const loginSection = document.getElementById('login-wrapper');
const dashboardSection = document.getElementById('dashboard-section');
const loginForm = document.getElementById('login-form');
const loginError = document.getElementById('login-error');

// Elementos CRUD
const productForm = document.getElementById('product-form');
const inputNombre = document.getElementById('nombreProducto');
const inputPrecio = document.getElementById('precioProducto');
const inputCategoria = document.getElementById('categoriaProducto');
const inputImagen = document.getElementById('imgProducto'); // Nuevo
const inputIndice = document.getElementById('edit-index');
const tablaCuerpo = document.getElementById('tabla-productos');
const btnGuardar = document.getElementById('btnGuardar');
const btnCancelar = document.getElementById('btnCancelar');

// Elementos Sprint 2
const contadorElem = document.getElementById('contador-productos');
const buscadorElem = document.getElementById('buscador');
const filtroElem = document.getElementById('filtroCategoria');

// --- 1. LOGIN ---
if(loginForm){
    loginForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const u = document.getElementById('username').value.trim();
        const p = document.getElementById('password').value.trim();
        
        if(u === 'Alfredo' && p === '20240050'){
            localStorage.setItem('isLoggedIn', 'true');
            iniciarApp();
        } else {
            loginError.textContent = '❌ Credenciales incorrectas';
        }
    });
}

function iniciarApp(){
    if(loginSection) loginSection.style.display = 'none';
    if(dashboardSection) {
        dashboardSection.style.display = 'block';
        cargarProductos(); // Carga inicial
    }
}

function cerrarSesion(){
    localStorage.removeItem('isLoggedIn');
    location.reload();
}

document.addEventListener('DOMContentLoaded', () => {
    if(localStorage.getItem('isLoggedIn') === 'true') iniciarApp();
});

// --- 2. LOGICA CRUD ---

function cargarProductos() {
    let productos = JSON.parse(localStorage.getItem('productos')) || [];
    renderizarTabla(productos);
    actualizarContador(productos.length);
}

function renderizarTabla(lista) {
    tablaCuerpo.innerHTML = '';
    const noResults = document.getElementById('no-results');
    
    if(lista.length === 0) {
        noResults.classList.remove('hidden');
    } else {
        noResults.classList.add('hidden');
    }

    lista.forEach((p, index) => {
        // Buscamos el índice original en el array global para editar/borrar correctamente
        // aunque estemos filtrando. Usamos el ID único.
        const indexReal = buscarIndicePorID(p.id);

        const row = document.createElement('tr');
        // Validar si hay imagen o poner placeholder
        const img = p.imagen ? p.imagen : 'https://via.placeholder.com/40?text=IMG';

        row.innerHTML = `
            <td><img src="${img}" class="img-preview" alt="prod"></td>
            <td>${p.nombre}</td>
            <td><span class="badge">${p.categoria}</span></td>
            <td>RD$ ${parseFloat(p.precio).toFixed(2)}</td>
            <td>
                <button class="action-btn edit-btn" onclick="editar(${indexReal})"><i class="fas fa-edit"></i></button>
                <button class="action-btn delete-btn" onclick="eliminar(${indexReal})"><i class="fas fa-trash"></i></button>
            </td>
        `;
        tablaCuerpo.appendChild(row);
    });
}

// GUARDAR (Create / Update)
productForm.addEventListener('submit', (e) => {
    e.preventDefault();
    
    const nombre = inputNombre.value.trim();
    const precio = inputPrecio.value;
    const categoria = inputCategoria.value;
    const imagen = inputImagen.value.trim();
    const idEdicion = inputIndice.value;

    // HU-07: Validación Precio Negativo
    if(parseFloat(precio) < 0) {
        alert("⚠️ Error: El precio no puede ser negativo.");
        return; // Detiene la función, no guarda
    }

    let productos = JSON.parse(localStorage.getItem('productos')) || [];

    if(idEdicion === '') {
        // Crear Nuevo (Generamos ID único con timestamp)
        const nuevo = { id: Date.now(), nombre, precio, categoria, imagen };
        productos.push(nuevo);
    } else {
        // Editar Existente
        productos[idEdicion].nombre = nombre;
        productos[idEdicion].precio = precio;
        productos[idEdicion].categoria = categoria;
        productos[idEdicion].imagen = imagen;
        cancelarEdicion();
    }

    localStorage.setItem('productos', JSON.stringify(productos));
    
    // Limpiamos filtros para ver el nuevo producto
    buscadorElem.value = '';
    filtroElem.value = 'Todos';
    cargarProductos();
    productForm.reset();
});

// ELIMINAR
window.eliminar = function(index) {
    if(confirm('¿Seguro que deseas eliminar este producto?')) {
        let productos = JSON.parse(localStorage.getItem('productos')) || [];
        productos.splice(index, 1);
        localStorage.setItem('productos', JSON.stringify(productos));
        
        // Reset filtros y recargar
        buscadorElem.value = ''; 
        cargarProductos();
    }
};

// EDITAR
window.editar = function(index) {
    let productos = JSON.parse(localStorage.getItem('productos')) || [];
    const p = productos[index];

    inputNombre.value = p.nombre;
    inputPrecio.value = p.precio;
    inputCategoria.value = p.categoria;
    inputImagen.value = p.imagen || '';
    inputIndice.value = index;

    btnGuardar.textContent = 'Actualizar';
    btnGuardar.style.background = '#ffc107'; 
    btnGuardar.style.color = '#333';
    btnCancelar.classList.remove('hidden');
};

window.cancelarEdicion = function() {
    inputIndice.value = '';
    productForm.reset();
    btnGuardar.textContent = 'Guardar Producto';
    btnGuardar.style.background = ''; 
    btnGuardar.style.color = '';
    btnCancelar.classList.add('hidden');
};

// --- 3. FUNCIONES SPRINT 2 (Filtros y Contadores) ---

// HU-10 y HU-08: Filtrado combinado
window.filtrarProductos = function() {
    const texto = buscadorElem.value.toLowerCase();
    const cat = filtroElem.value;
    
    let productos = JSON.parse(localStorage.getItem('productos')) || [];

    const filtrados = productos.filter(p => {
        const matchNombre = p.nombre.toLowerCase().includes(texto);
        const matchCat = cat === 'Todos' || p.categoria === cat;
        return matchNombre && matchCat;
    });

    renderizarTabla(filtrados);
    // Nota: El contador no cambia al filtrar (generalmente muestra el total real), 
    // pero si quieres que cambie, usa: actualizarContador(filtrados.length);
}

// HU-09: Contador
function actualizarContador(n) {
    contadorElem.innerText = n;
}

// Auxiliar para encontrar índice real (necesario porque al filtrar cambian los índices visuales)
function buscarIndicePorID(idBuscado) {
    let productos = JSON.parse(localStorage.getItem('productos')) || [];
    return productos.findIndex(p => p.id === idBuscado);
}