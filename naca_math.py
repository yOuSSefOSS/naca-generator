import numpy as np

def calculate_naca4(m, p, t, c=1.0, num_points=100, spacing='cosine', close_te=False):
    """
    Calculate coordinates for a NACA 4-digit airfoil.
    m: Camber (%)
    p: Position of camber (%)
    t: Thickness (%)
    c: Chord length
    """
    m = m / 100.0
    p = p / 10.0
    t = t / 100.0

    if spacing == 'Linear':
        x = np.linspace(0, c, num_points)
    elif spacing == 'Cosine (Half)':
        beta = np.linspace(0, np.pi/2, num_points)
        x = c * (1 - np.cos(beta))
    else:  # Cosine (Full)
        beta = np.linspace(0, np.pi, num_points)
        x = c * (0.5 * (1 - np.cos(beta)))
    
    # Calculate thickness
    a4 = -0.1036 if close_te else -0.1015
    y_t = (t / 0.2) * c * (0.2969 * np.sqrt(x/c) - 0.1260 * (x/c) - 0.3516 * (x/c)**2 + 0.2843 * (x/c)**3 + a4 * (x/c)**4)
    
    # Calculate camber
    y_c = np.zeros_like(x)
    dyc_dx = np.zeros_like(x)
    
    if m > 0 and p > 0:
        front = x <= p * c
        back = x > p * c
        
        y_c[front] = (m / (p**2)) * (2 * p * (x[front]/c) - (x[front]/c)**2) * c
        y_c[back] = (m / ((1 - p)**2)) * ((1 - 2*p) + 2 * p * (x[back]/c) - (x[back]/c)**2) * c
        
        dyc_dx[front] = (2 * m / (p**2)) * (p - x[front]/c)
        dyc_dx[back] = (2 * m / ((1 - p)**2)) * (p - x[back]/c)
        
    theta = np.arctan(dyc_dx)
    
    x_u = x - y_t * np.sin(theta)
    y_u = y_c + y_t * np.cos(theta)
    x_l = x + y_t * np.sin(theta)
    y_l = y_c - y_t * np.cos(theta)
    
    # Combine upper and lower to form a continuous loop from TE to LE to TE
    x_coords = np.concatenate([x_u[::-1], x_l[1:]])
    y_coords = np.concatenate([y_u[::-1], y_l[1:]])
    
    return x_coords, y_coords, x, y_c, y_t
