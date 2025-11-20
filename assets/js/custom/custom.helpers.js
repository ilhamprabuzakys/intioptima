function showSwal(type='success', title='Berhasil', message='Proses berhasil dilakukan!', timer=0) {
    return Swal.fire({
        title,
        html: message,
        icon: type,
        timer,
        showConfirmButton: true,
        showCancelButton: false,
        confirmButtonText: 'Ok',
    });
}

function showSwalLoading(title='Loading', message='Harap tunggu...', timer=0) {
    return Swal.fire({
        title,
        html: message,
        timer,
        icon: 'info',
        showConfirmButton: false,
        didOpen: () => {
            Swal.showLoading()
        }
    })
}

async function showSwalConfirm(title='Konfirmasi', message='Apakah anda yakin ingin melanjutkan?', type='warning', timer=0) {
    return Swal.fire({
        title,
        html: message,
        icon: type,
        showCancelButton: true,
        confirmButtonText: 'Ya',
        cancelButtonText: 'Batal',
        timer,
    })
}

function hideSwal() {
    Swal.close()
}