import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from shopritebot.analysis.pandas_analysis import load_price_history

def plot_price_trends(output_path: str = "price_trends.png"):
    """Generate a price trend chart for all tracked products."""
    df = load_price_history()

    if df.empty:
        print("No data to plot.")
        return

    products = df['product_name'].unique()

    fig, ax = plt.subplots(figsize=(14, 7))

    for product in products:
        product_df = df[df['product_name'] == product].sort_values('scraped_at')
        if len(product_df) >= 1:
            ax.plot(
                product_df['scraped_at'],
                product_df['price'],
                marker='o',
                label=product[:40]  # truncate long names
            )

    ax.set_title("Chicken Wing Price Trends — ShopRite Store 573", fontsize=14)
    ax.set_xlabel("Date")
    ax.set_ylabel("Price ($)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
    ax.legend(loc='upper left', bbox_to_anchor=(1, 1), fontsize=7)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    print(f"Chart saved to {output_path}")
    plt.close()

if __name__ == "__main__":
    plot_price_trends()