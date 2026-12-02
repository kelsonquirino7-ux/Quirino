# v2 — trilha animada (Magnific Lyria, 117 BPM). Trilha começa em M0 (1ª batida).
M0=6.62
B={0:6.62,6:9.64,23:18.13,27:20.13,31:22.13,35:24.13,39:26.15,43:28.14,47:30.14,51:32.14,55:34.13,59:36.15,67:40.15,72:42.63,78:45.63}
t=lambda i: round(B[i]-M0,3)
END=round(t(78)+0.5,3)
# (clip, src_in, t_ini, t_fim, transicao_na_entrada, dur, zoom_ini, zoom_fim)
SEG=[
 ("ABERT",0.0, 0,     t(6), None,0,   1.00,1.00),   # nuvem-letra no céu (abertura_comp.mp4)
 ("6669",0.0, t(6),  t(23),"punch",0, 1.00,1.04),   # fala 1
 ("6658",0.5, t(23), t(27),"whipL",0.3,1.06,1.00),  # ESTRUTURA
 ("6666",1.5, t(27), t(31),None,0,   1.00,1.06),    # COBERTURA
 ("6661",0.8, t(31), t(35),None,0,   1.06,1.00),    # COBERTURA
 ("6659",0.5, t(35), t(39),"whipU",0.3,1.00,1.07),  # REVESTIMENTO
 ("6662",3.0, t(39), t(43),"punch",0,1.00,1.10),    # SALAS DE AULA
 ("6663",0.0, t(43), t(47),None,0,   1.00,1.06),    # SALAS DE AULA
 ("6660",2.0, t(47), t(51),"whipL",0.3,1.06,1.00),  # ACABAMENTO
 ("6664",2.0, t(51), t(55),None,0,   1.00,1.06),    # ACABAMENTO
 ("6665",0.5, t(55), t(59),"whipR",0.3,1.06,1.00),  # PINTURA
 ("6665",2.5, t(59), t(67),None,0,   1.00,1.00),    # sob o card
 ("6672",0.0, t(67), t(72),None,0,   1.00,1.05),    # fala final (card se dissolve por cima)
 ("6672",2.4, t(72), END, None,0,    1.00,1.00),    # sob a vinheta
]
