/* --------------------------
 * FIX OFFCANVAS BACKDROPS
----------------------------- */
const offCanvasBackdrops = $('.offcanvas-backdrop.fade show');
for (let i = 1; i < offCanvasBackdrops.length; i++) {
    $(offCanvasBackdrops[i]).remove();
}

/* --------------------------
 * FIX MODAL BACKDROPS
----------------------------- */
if ($.fn.modal && $.fn.modal.Constructor && $.fn.modal.Constructor.prototype.show) {
    const originalModalShow = $.fn.modal.Constructor.prototype.show;
    $.fn.modal.Constructor.prototype.show = function () {
        // Panggil fungsi asli
        originalModalShow.apply(this, arguments);

        // Setelah modal terbuka, hapus elemen berlebih
        const modalBackdrops = $('.modal-backdrop.fade.show');
        for (let i = 1; i < modalBackdrops.length; i++) {
            $(modalBackdrops[i]).remove();
        }
    };
}
