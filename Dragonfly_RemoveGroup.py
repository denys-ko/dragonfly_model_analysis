import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches

def simulate_group_isolation(a=4, h=2, g=9, p=2, fail_grp=0):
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
        is_grp_isolated = (grp == fail_grp)

        group_circle = patches.Circle((gx, gy), R_group, fill=True,
                                      facecolor='#fee2e2' if is_grp_isolated else '#f0f4f8',
                                      edgecolor='#dc2626' if is_grp_isolated else '#64748b',
                                      linestyle='--' if not is_grp_isolated else '-',
                                      linewidth=2.2 if is_grp_isolated else 1.2, zorder=1)
        ax.add_patch(group_circle)
        ax.text((R_main + R_group + 0.6) * np.cos(theta_g),
                (R_main + R_group + 0.6) * np.sin(theta_g),
                f'Група {grp} (ІЗОЛЬОВАНА)' if is_grp_isolated else f'Група {grp}',
                ha='center', va='center', fontsize=10, fontweight='bold',
                color='#dc2626' if is_grp_isolated else '#1e293b')

        for r in range(a):
            theta_r = theta_g + (2 * np.pi * r / a) + np.pi / 4
            rx, ry = gx + r_router * np.cos(theta_r), gy + r_router * np.sin(theta_r)
            routers[(grp, r)] = (rx, ry)

            router_box = patches.Rectangle((rx - 0.14, ry - 0.14), 0.28, 0.28,
                                           facecolor='#f59e0b' if is_grp_isolated else '#2563eb',
                                           edgecolor='#78350f' if is_grp_isolated else '#1e3a8a',
                                           zorder=4)
            ax.add_patch(router_box)

            for node in range(p):
                theta_n = theta_r + 0.35 * (node - (p - 1) / 2)
                nx, ny = rx + r_node_offset * np.cos(theta_n), ry + r_node_offset * np.sin(theta_n)

                ax.plot([rx, nx], [ry, ny], color='#94a3b8', linewidth=0.9, zorder=2)
                node_circle = patches.Circle((nx, ny), 0.08,
                                             facecolor='#fbbf24' if is_grp_isolated else '#10b981',
                                             edgecolor='#78350f' if is_grp_isolated else '#065f46',
                                             zorder=5)
                ax.add_patch(node_circle)

    # 2. Локальні канали (усередині ізольованої групи зберігаються)
    for grp in range(g):
        for r1 in range(a):
            for r2 in range(r1 + 1, a):
                x1, y1 = routers[(grp, r1)]
                x2, y2 = routers[(grp, r2)]
                ax.plot([x1, x2], [y1, y2], color='#1e293b', linewidth=1.8, zorder=3)

    # 3. Глобальні канали (усі 8 каналів ізольованої групи розірвані)
    port_usage = {grp: 0 for grp in range(g)}
    for g1 in range(g):
        for g2 in range(g1 + 1, g):
            r1, r2 = port_usage[g1] // h, port_usage[g2] // h
            port_usage[g1] += 1
            port_usage[g2] += 1

            x1, y1 = routers[(g1, r1)]
            x2, y2 = routers[(g2, r2)]

            if g1 == fail_grp or g2 == fail_grp:
                ax.plot([x1, x2], [y1, y2], color='#dc2626', linestyle=':', linewidth=1.5, alpha=0.8, zorder=3)
            else:
                ax.plot([x1, x2], [y1, y2], color='#10b981', alpha=0.35, linewidth=1.2, zorder=2)

    # 4. Інформаційний блок
    stats_text = (
        f"СЦЕНАРІЙ 3: Ізоляція групи\n"
        f"Об'єкт: Група {fail_grp} (повний відріз)\n"
        f"───────────────────────────────\n"
        f"• Доступно в кластері: {p*a*(g-1)} / {p*a*g} вузлів\n"
        f"• Ізольовано: {a} маршрутизатори, {p*a} вузлів\n"
        f"• Розірвано глобальних каналів: {a*h}\n"
        f"• Діаметр решти 8 груп: 3 хопи (K_8)\n"
        f"• Бісекція решти кластера: 16 каналів\n"
        f"• Статус: Локальна робота всередині Гр.0"
    )
    ax.text(-15.0, 14.0, stats_text, fontsize=9.5, va='top', ha='left', family='monospace',
            bbox=dict(boxstyle='round,pad=0.6', facecolor='#f8fafc', edgecolor='#94a3b8'))

    legend_elements = [
        patches.Patch(facecolor='#f59e0b', edgecolor='#78350f', label='Ізольовані маршрутизатори (4)'),
        patches.Patch(facecolor='#fbbf24', edgecolor='#78350f', label='Ізольовані вузли (8)'),
        plt.Line2D([0], [0], color='#dc2626', linestyle=':', lw=1.6, label='Розірвані глобальні канали (8)'),
        plt.Line2D([0], [0], color='#10b981', lw=1.5, label='Активні канали кластера K_8 (28)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', frameon=True, fontsize=9.5)
    plt.title('Сценарій 3: Повна ізоляція групи від глобальної мережі', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('scenario_3_group_isolation.png', dpi=300)
    plt.show()

if __name__ == '__main__':
    simulate_group_isolation()
