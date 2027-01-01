/* ================= PRODUCTS ================= */

const products = [

    {
        id: 1,
        name: "Classic Oversized T-Shirt",
        cat: "Men",
        price: 799,
        icon: "👕"
    },

    {
        id: 2,
        name: "Denim Casual Shirt",
        cat: "Men",
        price: 1299,
        icon: "👔"
    },

    {
        id: 3,
        name: "Relaxed Fit Jeans",
        cat: "Men",
        price: 1599,
        icon: "👖"
    },

    {
        id: 4,
        name: "Floral Summer Dress",
        cat: "Women",
        price: 1899,
        icon: "👗"
    },

    {
        id: 5,
        name: "Everyday Handbag",
        cat: "Women",
        price: 1499,
        icon: "👜"
    },

    {
        id: 6,
        name: "Comfort Hoodie",
        cat: "Kids",
        price: 899,
        icon: "🧥"
    },

    {
        id: 7,
        name: "Kids Casual Set",
        cat: "Kids",
        price: 1099,
        icon: "🧒"
    },

    {
        id: 8,
        name: "Classic Sneakers",
        cat: "Accessories",
        price: 1799,
        icon: "👟"
    }

];


/* ================= CART ================= */

let cart =
    JSON.parse(
        localStorage.getItem("cart") || "[]"
    );


/* ================= WISHLIST ================= */

let wishlist =
    JSON.parse(
        localStorage.getItem("wishlist") || "[]"
    );


/* ================= SAVE DATA ================= */

function save() {

    localStorage.setItem(
        "cart",
        JSON.stringify(cart)
    );

    localStorage.setItem(
        "wishlist",
        JSON.stringify(wishlist)
    );

    updateCounts();
}


/* ================= PRODUCT DISPLAY ================= */

function renderProducts() {

    const search =
        document
            .getElementById("search")
            .value
            .toLowerCase();


    const category =
        document
            .getElementById("category")
            .value;


    const list =
        products.filter(

            product =>

                (
                    category === "All" ||
                    product.cat === category
                )

                &&

                product.name
                    .toLowerCase()
                    .includes(search)

        );


    const productBox =
        document.getElementById("products");


    productBox.innerHTML =

        list.map(

            product => `

            <article class="card">

                <button
                    class="heart"
                    onclick="toggleWish(${product.id})"
                >

                    ${
                        wishlist.includes(product.id)
                            ? "♥"
                            : "♡"
                    }

                </button>


                <div class="pic">

                    ${product.icon}

                </div>


                <div class="info">

                    <div class="meta">

                        ${product.cat}

                    </div>


                    <h3>

                        ${product.name}

                    </h3>


                    <div class="price">

                        ₹${product.price.toLocaleString("en-IN")}

                    </div>


                    <button
                        class="add"
                        onclick="addCart(${product.id})"
                    >

                        Add to Cart

                    </button>

                </div>

            </article>

            `

        ).join("")

        ||

        '<div class="empty">No products found.</div>';


    updateCounts();
}


/* ================= COUNTERS ================= */

function updateCounts() {

    document.getElementById(
        "cartCount"
    ).textContent =

        cart.reduce(
            (total, item) =>
                total + item.qty,
            0
        );


    document.getElementById(
        "wishCount"
    ).textContent = wishlist.length;
}


/* ================= ADD TO CART ================= */

function addCart(id) {

    let item =
        cart.find(
            product =>
                product.id === id
        );


    if (item) {

        item.qty++;

    }

    else {

        cart.push({
            id: id,
            qty: 1
        });

    }


    save();

    openCart();
}


/* ================= CHANGE QUANTITY ================= */

function changeQty(id, difference) {

    let item =
        cart.find(
            product =>
                product.id === id
        );


    if (item) {

        item.qty += difference;


        if (item.qty <= 0) {

            cart =
                cart.filter(
                    product =>
                        product.id !== id
                );

        }

    }


    save();

    renderCart();
}


/* ================= RENDER CART ================= */

function renderCart() {

    const box =
        document.getElementById(
            "cartItems"
        );


    if (!cart.length) {

        box.innerHTML =
            '<div class="empty">Your cart is empty.</div>';

        document.getElementById(
            "cartTotal"
        ).textContent = "";

        return;
    }


    let total = 0;


    box.innerHTML =

        cart.map(

            item => {

                const product =
                    products.find(
                        p =>
                            p.id === item.id
                    );


                total +=
                    product.price *
                    item.qty;


                return `

                <div class="cart-row">

                    <div class="mini">

                        ${product.icon}

                    </div>


                    <div>

                        <b>
                            ${product.name}
                        </b>


                        <div class="meta">

                            ₹${product.price.toLocaleString("en-IN")}
                            × ${item.qty}

                        </div>


                        <div>

                            <button
                                onclick="changeQty(${product.id}, -1)"
                            >
                                −
                            </button>

                            ${item.qty}

                            <button
                                onclick="changeQty(${product.id}, 1)"
                            >
                                +
                            </button>

                        </div>

                    </div>


                    <button
                        class="remove"
                        onclick="changeQty(${product.id}, -999)"
                    >
                        ✕
                    </button>

                </div>

                `;

            }

        ).join("");


    document.getElementById(
        "cartTotal"
    ).textContent =

        "Total: ₹" +
        total.toLocaleString("en-IN");
}


/* ================= OPEN CART ================= */

function openCart() {

    document.getElementById(
        "overlay"
    ).style.display = "block";


    document.getElementById(
        "cartPanel"
    ).style.display = "block";


    document.getElementById(
        "wishPanel"
    ).style.display = "none";


    renderCart();
}


/* ================= CLOSE CART ================= */

function closeCart() {

    document.getElementById(
        "overlay"
    ).style.display = "none";
}


/* ================= WISHLIST ================= */

function toggleWish(id) {

    if (wishlist.includes(id)) {

        wishlist =
            wishlist.filter(
                item => item !== id
            );

    }

    else {

        wishlist.push(id);

    }


    save();

    renderProducts();
}


/* ================= SHOW WISHLIST ================= */

function showWishlist() {

    document.getElementById(
        "overlay"
    ).style.display = "block";


    document.getElementById(
        "cartPanel"
    ).style.display = "none";


    document.getElementById(
        "wishPanel"
    ).style.display = "block";


    document.getElementById(
        "wishItems"
    ).innerHTML =

        wishlist.length

        ?

        wishlist.map(

            id => {

                const product =
                    products.find(
                        p => p.id === id
                    );


                return `

                <div class="wish-row">

                    <div class="mini">

                        ${product.icon}

                    </div>


                    <div>

                        <b>
                            ${product.name}
                        </b>


                        <div>

                            ₹${product.price.toLocaleString("en-IN")}

                        </div>


                        <button
                            class="add"
                            onclick="addCart(${product.id})"
                        >

                            Add to Cart

                        </button>

                    </div>

                </div>

                `;

            }

        ).join("")

        :

        '<div class="empty">Your wishlist is empty.</div>';
}


/* ================= CLOSE PANELS ================= */

function closePanels(event) {

    if (
        !event ||
        event.target.id === "overlay"
    ) {

        document.getElementById(
            "overlay"
        ).style.display = "none";

    }
}


/* ================= CHECKOUT ================= */

function checkout() {

    if (!cart.length) {

        alert(
            "Your cart is empty."
        );

        return;
    }


    document.getElementById(
        "checkoutModal"
    ).style.display = "flex";
}


/* ================= CLOSE CHECKOUT ================= */

function closeCheckout() {

    document.getElementById(
        "checkoutModal"
    ).style.display = "none";
}


/* ================= PLACE ORDER ================= */

function placeOrder(event) {

    event.preventDefault();


    alert(
        "🎉 Order placed successfully! Thank you for shopping with UrbanWear."
    );


    cart = [];


    save();

    closeCheckout();

    closeCart();

    renderProducts();
}


/* ================= CATEGORY FILTER ================= */

function filterCategory(category) {

    document.getElementById(
        "category"
    ).value = category;


    document
        .getElementById("shop")
        .scrollIntoView();


    renderProducts();
}


/* ================= SEARCH ================= */

function focusSearch() {

    document
        .getElementById("shop")
        .scrollIntoView();


    setTimeout(

        () => {

            document
                .getElementById("search")
                .focus();

        },

        300

    );
}


/* ================= NEWSLETTER ================= */

function subscribe(event) {

    event.preventDefault();


    alert(
        "Thanks for subscribing! Your 10% welcome offer is ready."
    );


    event.target.reset();
}


/* ================= START APPLICATION ================= */

renderProducts();