import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches

def simulate_node_failure(a=4, h=2, g=9, p=2, fail_grp=0, fail_r=0, fail_node=0):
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

            router_box = patches.Rectangle((rx - 0.14, ry - 0.14), 0.28, 0.28,
                                           facecolor='#2563eb', edgecolor='#1e3a8a', zorder=4)
            ax.add_patch(router_box)

            for node in range(p):
                theta_n = theta_r + 0.35 * (node - (p - 1) / 2)
                nx, ny = rx + r_node_offset * np.cos(theta_n), ry + r_node_offset * np.sin(theta_n)

                is_failed = (grp == fail_grp and r == fail_r and node == fail_node)
                if is_failed:
                    ax.plot([rx, nx], [ry, ny], color='#ef4444', linestyle=':', linewidth=1.5, zorder=3)
                    ax.scatter([nx], [ny], marker='X', s=140, color='#dc2626', edgecolor='black', zorder=6)
                else:
                    ax.plot([rx, nx], [ry, ny], color='#94a3b8', linewidth=0.9, zorder=2)
                    node_circle = patches.Circle((nx, ny), 0.08, facecolor='#10b981', edgecolor='#065f46', zorder=5)
                    ax.add_patch(node_circle)

    # 2. Локальні та глобальні канали (усі активні)
    for grp in range(g):
        for r1 in range(a):
            for r2 in range(r1 + 1, a):
                x1, y1 = routers[(grp, r1)]
                x2, y2 = routers[(grp, r2)]
                ax.plot([x1, x2], [y1, y2], color='#1e293b', linewidth=1.8, zorder=3)

    port_usage = {grp: 0 for grp in range(g)}
    for g1 in range(g):
        for g2 in range(g1 + 1, g):
            r1, r2 = port_usage[g1] // h, port_usage[g2] // h
            port_usage[g1] += 1
            port_usage[g2] += 1
            x1, y1 = routers[(g1, r1)]
            x2, y2 = routers[(g2, r2)]
            ax.plot([x1, x2], [y1, y2], color='#ef4444', alpha=0.35, linewidth=1.1, zorder=2)

    # 3. Інформаційний блок
    stats_text = (
        f"СЦЕНАРІЙ 1: Відмова рядової ноди\n"
        f"Об'єкт: Група {fail_grp}, R{fail_r}, Вузол {fail_node}\n"
        f"───────────────────────────────\n"
        f"• Активних вузлів: {p*a*g - 1} / {p*a*g} (-1.4%)\n"
        f"• Активних маршрутизаторів: {a*g} / {a*g}\n"
        f"• Діаметр (R / вузли): 3 / 5 (без змін)\n"
        f"• Маршрутизація: Штатна (мінімальна)\n"
        f"• Вплив на мережу: Відсутній"
    )
    ax.text(-15.0, 14.0, stats_text, fontsize=9.5, va='top', ha='left', family='monospace',
            bbox=dict(boxstyle='round,pad=0.6', facecolor='#f8fafc', edgecolor='#94a3b8'))

    legend_elements = [
        patches.Patch(facecolor='#2563eb', label='Активний маршрутизатор (36)'),
        patches.Patch(facecolor='#10b981', label='Активний вузол (71)'),
        plt.Line2D([0], [0], marker='X', color='w', markerfacecolor='#dc2626', markersize=10, label='Відмова вузла (1)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', frameon=True, fontsize=9.5)
    plt.title('Сценарій 1: Вихід з ладу рядової обчислювальної ноди', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('scenario_1_node_failure.png', dpi=300)
    plt.show()

if __name__ == '__main__':
    simulate_node_failure()
