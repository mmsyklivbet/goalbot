def val(x):
    if x is None:
        return 0
    return x


def goal_model(stats):

    shots = val(stats.get("shots", 0))
    attacks = val(stats.get("dangerous_attacks", 0))
    corners = val(stats.get("corners", 0))
    xg = val(stats.get("xg", 0))

    pressure = (
        shots * 0.30 +
        attacks * 0.25 +
        corners * 0.15 +
        xg * 0.30
    )

    return pressure / 10