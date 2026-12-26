import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches

def draw_dragonfly(a=4, h=2, g=9, p=2):
    """
    Візуалізація топології Dragonfly з розрахунком основних параметрів.
    """
    # --- 1. Розрахунок основних параметрів мережі ---
    total_routers = a * g                           # Загальна кількість маршрутизаторів (36)
    total_nodes = p * total_routers                 # Загальна кількість обчислювальних вузлів (72)
    router_radix = p + (a - 1) + h                  # Ступінь (кількість портів) маршрутизатора (7)
    
    local_links = g * (a * (a - 1) // 2)            # Кількість локальних каналів (54)
    global_links = (g * a * h) // 2                 # Кількість глобальних каналів (36)
    total_links = local_links + global_links        # Усього міжкомутаторних каналів (90)
    
    diameter_routers = 3                            # Діаметр мережі між маршрутизаторами (хопи)
    diameter_nodes = 5                              # Діаметр мережі між вузлами (хопи)
    
    # Бісекційна смуга пропускання (кількість глобальних каналів у перерізі)
    # Для непарного g групи діляться на floor(g/2) та ceil(g/2)
    links_per_group_pair = (a * h) / (g - 1)
    bisection_links = int((g // 2) * (g - g // 2) * links_per_group_pair) # 4 * 5 * 1 = 20

    # --- 2. Налаштування полотна ---
    fig, ax = plt.subplots(figsize=(14, 12))
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_xlim(-15.5, 15.5)
    ax.set_ylim(-14.5, 14.5)

    R_main = 10.0       # Радіус великого кола (розташування груп)
    R_group = 1.6       # Радіус кола самої групи
    r_router = 0.28     # Радіус розміщення маршрутизаторів усередині групи
    r_node_offset = 0.6 # Відступ термінальних вузлів від маршрутизатора

    routers = {}

    # --- 3. Побудова груп, маршрутизаторів і вузлів ---
    for grp in range(g):
        theta_g = 2 * np.pi * grp / g - np.pi / 2
        gx = R_main * np.cos(theta_g)
        gy = R_main * np.sin(theta_g)

        group_circle = patches.Circle((gx, gy), R_group, fill=True, 
                                      facecolor='#f0f4f8', edgecolor='#64748b', 
                                      linestyle='--', linewidth=1.2, zorder=1)
        ax.add_patch(group_circle)

        label_x = (R_main + R_group + 0.55) * np.cos(theta_g)
        label_y = (R_main + R_group + 0.55) * np.sin(theta_g)
        ax.text(label_x, label_y, f'Група {grp}', ha='center', va='center', 
                fontsize=10, fontweight='bold', color='#1e293b')

        for r in range(a):
            theta_r = theta_g + (2 * np.pi * r / a) + np.pi / 4
            rx = gx + r_router * np.cos(theta_r)
            ry = gy + r_router * np.sin(theta_r)
            routers[(grp, r)] = (rx, ry)

            router_box = patches.Rectangle((rx - 0.14, ry - 0.14), 0.28, 0.28, 
                                           facecolor='#2563eb', edgecolor='#1e3a8a', 
                                           zorder=4)
            ax.add_patch(router_box)

            for node in range(p):
                angle_spread = 0.35 * (node - (p - 1) / 2)
                theta_n = theta_r + angle_spread
                nx = rx + r_node_offset * np.cos(theta_n)
                ny = ry + r_node_offset * np.sin(theta_n)

                ax.plot([rx, nx], [ry, ny], color='#94a3b8', linewidth=0.9, zorder=2)
                node_circle = patches.Circle((nx, ny), 0.08, facecolor='#10b981', 
                                             edgecolor='#065f46', zorder=5)
                ax.add_patch(node_circle)

    # --- 4. Локальні та глобальні канали ---
    for grp in range(g):
        for r1 in range(a):
            for r2 in range(r1 + 1, a):
                x1, y1 = routers[(grp, r1)]
                x2, y2 = routers[(grp, r2)]
                ax.plot([x1, x2], [y1, y2], color='#1e293b', linewidth=1.8, zorder=3)

    port_usage = {grp: 0 for grp in range(g)}
    for g1 in range(g):
        for g2 in range(g1 + 1, g):
            r1 = port_usage[g1] // h
            r2 = port_usage[g2] // h
            port_usage[g1] += 1
            port_usage[g2] += 1

            x1, y1 = routers[(g1, r1)]
            x2, y2 = routers[(g2, r2)]
            ax.plot([x1, x2], [y1, y2], color='#ef4444', alpha=0.45, 
                    linewidth=1.1, zorder=2)

    # --- 5. Інформаційний блок із розрахунками на графіку ---
    stats_text = (
        f"Вхідні параметри:\n"
        f" • a = {a} (маршрутизаторів у групі)\n"
        f" • h = {h} (глобальних портів на R)\n"
        f" • g = {g} (груп у мережі)\n"
        f" • p = {p} (вузлів на маршрутизатор)\n"
        f"──────────────────────────\n"
        f"Розрахункові характеристики:\n"
        f" • Усього маршрутизаторів (R): {total_routers}\n"
        f" • Усього вузлів (N): {total_nodes}\n"
        f" • Ступінь маршрутизатора (k): {router_radix}\n"
        f" • Локальні канали: {local_links}\n"
        f" • Глобальні канали: {global_links}\n"
        f" • Діаметр (між R / між вузлами): {diameter_routers} / {diameter_nodes}\n"
        f" • Бісекція: {bisection_links} глобальних каналів"
    )

    ax.text(-15.0, 14.0, stats_text, fontsize=9.5, va='top', ha='left',
            family='monospace', color='#0f172a',
            bbox=dict(boxstyle='round,pad=0.6', facecolor='#f8fafc', 
                      edgecolor='#94a3b8', linewidth=1.2))

    # --- 6. Легенда ---
    legend_elements = [
        patches.Patch(facecolor='#2563eb', edgecolor='#1e3a8a', label=f'Маршрутизатор ({total_routers} шт.)'),
        patches.Patch(facecolor='#10b981', edgecolor='#065f46', label=f'Обчислювальний вузол ({total_nodes} шт.)'),
        plt.Line2D([0], [0], color='#1e293b', lw=2, label=f'Локальний канал ({local_links} шт.)'),
        plt.Line2D([0], [0], color='#ef4444', lw=1.5, alpha=0.7, label=f'Глобальний канал ({global_links} шт.)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', frameon=True, 
              facecolor='#f8fafc', edgecolor='#94a3b8', fontsize=9.5)

    plt.title(f'Топологія мережі Dragonfly (a={a}, h={h}, g={g}, p={p})', 
              fontsize=14, fontweight='bold', pad=10)
    plt.tight_layout()
    plt.savefig('dragonfly_with_stats.png', dpi=300)
    plt.show()

if __name__ == '__main__':
    draw_dragonfly(a=4, h=2, g=9, p=2)
