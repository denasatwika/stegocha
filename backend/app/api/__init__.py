"""Lapisan HTTP. Tipis: validasi input, panggil services, bentuk response.

Konversi hex <-> bytes untuk kunci dilakukan di lapisan ini,
sehingga modul crypto/ dan stego/ hanya bekerja dengan bytes.
"""
