import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches

def simulate_router_isolation(a=4, h=2, g=9, p=2, fail_grp=0, fail_r=0):
    fig, ax = plt.subplots(figsize=(14, 12))
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_xlim(-15.5, 15.5)
    ax.set_ylim(-14.5, 14.5)

    R_main, R_group, r_router, r_node_offset = 10.0, 1.6, 0.28, 0.6
    routers = {}

    # 1. Побудова груп, маршрутизаторів та вузлів
    for grp in range(g):
        theta_g = 2 * np.pi * grp / g - np.pi / 2
        gx, gy = R_main * np.cos(theta_g), R_main * np.sin(theta_g)

        group_circle = patches.Circle((gx, gy), R_group, fill=True,
                                      facecolor='#f0f4f8', edgecolor='#64748b',
                                      linestyle='--', linewidth=1.2, zorder=1)
        ax.add_patch(group_circle)
        ax.text((R_main + R_group + 0.55) * np.cos(theta_g),
                (R_main + R_group + 0.55) * np.sin(theta_g),
                f'Група {grp}', ha='center', va='center', fontsize=10, fontweight='bold')

        for r in range(a):
            theta_r = theta_g + (2 * np.pi * r / a) + np.pi / 4
            rx, ry = gx + r_router * np.cos(theta_r), gy + r_router * np.sin(theta_r)
            routers[(grp, r)] = (rx, ry)

            is_r_failed = (grp == fail_grp and r == fail_r)

            if is_r_failed:
                ax.scatter([rx], [ry], marker='X', s=180, color='#dc2626', edgecolor='black', zorder=6)
            else:
                router_box = patches.Rectangle((rx - 0.14, ry - 0.14), 0.28, 0.28,
                                               facecolor='#2563eb', edgecolor='#1e3a8a', zorder=4)
                ax.add_patch(router_box)

            for node in range(p):
                theta_n = theta_r + 0.35 * (node - (p - 1) / 2)
                nx, ny = rx + r_node_offset * np.cos(theta_n), ry + r_node_offset * np.sin(theta_n)

                if is_r_failed:
                    ax.plot([rx, nx], [ry, ny], color='#94a3b8', linestyle=':', linewidth=0.9, zorder=2)
                    node_circle = patches.Circle((nx, ny), 0.08, facecolor='#cbd5e1', edgecolor='#64748b', zorder=5)
                else:
                    ax.plot([rx, nx], [ry, ny], color='#94a3b8', linewidth=0.9, zorder=2)
                    node_circle = patches.Circle((nx, ny), 0.08, facecolor='#10b981', edgecolor='#065f46', zorder=5)
                ax.add_patch(node_circle)

    # 2. Локальні канали
    for grp in range(g):
        for r1 in range(a):
            for r2 in range(r1 + 1, a):
                x1, y1 = routers[(grp, r1)]
                x2, y2 = routers[(grp, r2)]
                if grp == fail_grp and (r1 == fail_r or r2 == fail_r):
                    ax.plot([x1, x2], [y1, y2], color='#dc2626', linestyle=':', linewidth=1.2, zorder=3)
                else:
                    ax.plot([x1, x2], [y1, y2], color='#1e293b', linewidth=1.8, zorder=3)

    # 3. Глобальні канали та фіксація зв'язків для обхідного шляху
    port_usage = {grp: 0 for grp in range(g)}
    global_edges = {}

    for g1 in range(g):
        for g2 in range(g1 + 1, g):
            r1, r2 = port_usage[g1] // h, port_usage[g2] // h
            port_usage[g1] += 1
            port_usage[g2] += 1
            global_edges[(g1, g2)] = ((g1, r1), (g2, r2))

            x1, y1 = routers[(g1, r1)]
            x2, y2 = routers[(g2, r2)]

            is_link_failed = ((g1 == fail_grp and r1 == fail_r) or (g2 == fail_grp and r2 == fail_r))
            if is_link_failed:
                ax.plot([x1, x2], [y1, y2], color='#dc2626', linestyle='--', linewidth=1.6, alpha=0.85, zorder=3)
            else:
                ax.plot([x1, x2], [y1, y2], color='#ef4444', alpha=0.25, linewidth=1.0, zorder=2)

    # 4. Візуалізація немінімального маршруту (Група 0 -> Група 3 -> Група 1)
    # Прямий канал (0,0)-(1,0) втрачено, тому трафік іде через транзитного сусіда (Групу 3)
    src_r = (0, 1) # Маршрутизатор R1 у Групі 0 (має зв'язок з Групою 3)
    (g0_r, g3_r) = global_edges[(0, 3)]
    (g1_r, g3_r2) = global_edges[(1, 3)]

    detour_nodes = [src_r, g0_r, g3_r, g3_r2, g1_r]
    for i in range(len(detour_nodes) - 1):
        p1, p2 = routers[detour_nodes[i]], routers[detour_nodes[i+1]]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='#0284c7', linewidth=3.2, zorder=5)

    # 5. Інформаційний блок
    stats_text = (
        f"СЦЕНАРІЙ 2: Ізоляція маршрутизатора\n"
        f"Об'єкт: Група {fail_grp}, R{fail_r}\n"
        f"───────────────────────────────\n"
        f"• Активних вузлів: {p*a*g - p} / {p*a*g} (-{p} вузли)\n"
        f"• Активних маршрутизаторів: {a*g - 1} / {a*g}\n"
        f"• Втрачено каналів: 3 лок. + 2 глоб.\n"
        f"• Локальний діаметр (R): зріс з 3 до 4\n"
        f"• Маршрутизація: Обхідна (UGAL)\n"
        f"  Приклад: Гр.0 -> Гр.3 -> Гр.1"
    )
    ax.text(-15.0, 14.0, stats_text, fontsize=9.5, va='top', ha='left', family='monospace',
            bbox=dict(boxstyle='round,pad=0.6', facecolor='#f8fafc', edgecolor='#94a3b8'))

    legend_elements = [
        plt.Line2D([0], [0], marker='X', color='w', markerfacecolor='#dc2626', markersize=10, label='Ізольований R0 (відмова)'),
        patches.Patch(facecolor='#cbd5e1', edgecolor='#64748b', label='Недоступні вузли (2)'),
        plt.Line2D([0], [0], color='#dc2626', linestyle='--', lw=1.6, label='Втрачені глобальні канали (2)'),
        plt.Line2D([0], [0], color='#0284c7', lw=3.2, label='Обхідний маршрут (UGAL)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', frameon=True, fontsize=9.5)
    plt.title('Сценарій 2: Ізоляція маршрутизатора та активація обхідного маршруту', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('scenario_2_router_isolation.png', dpi=300)
    plt.show()

if __name__ == '__main__':
    simulate_router_isolation()
