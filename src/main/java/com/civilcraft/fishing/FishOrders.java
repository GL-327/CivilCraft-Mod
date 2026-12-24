package com.civilcraft.fishing;

import com.civilcraft.fishing.Fish.Group;
import com.civilcraft.items.Rarity;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** The kitchens' standing orders: three a day for each angler, one species at a minimum length, paid above the usual price. */
public final class FishOrders {
	public static final int PER_DAY = 3;
	/** What an order pays compared with the same fish sold across the counter. */
	public static final double PREMIUM = 1.8;
	/** All three orders of a day together pay at most this share of the daily limit. */
	public static final double LIMIT_SHARE = 0.25;

	/** One order. {@code coins} is fixed when it is posted. */
	public static final class Order {
		public String fish = "";
		public int minCm;
		public int count;
		public long coins;
		public boolean done;
	}

	private FishOrders() {
	}

	/** Species an order may ask for: caught at the angler's level, plain enough to find and with an item of its own. */
	public static List<Fish> eligible(int level) {
		return FishCatalog.custom().stream().filter(fish -> fish.minLevel() <= level && fish.rarity.ordinal() <= Rarity.RARE.ordinal()
			&& fish.group != Group.ODD && fish.needsSky() == null).toList();
	}

	/** The day's orders for one angler. The same seed and level always give the same three. */
	public static List<Order> generate(long seed, int level) {
		List<Fish> pool = new ArrayList<>(eligible(level));
		Random random = new Random(seed);
		List<Order> orders = new ArrayList<>();
		long perOrderLimit = Math.round(FishMarket.dailyLimit(level) * LIMIT_SHARE / PER_DAY);
		for (int i = 0; i < PER_DAY && !pool.isEmpty(); i++) {
			Fish fish = pool.remove(random.nextInt(pool.size()));
			Order order = new Order();
			order.fish = fish.id;
			order.count = 1 + random.nextInt(fish.weight >= 80 ? 3 : 2);
			order.minCm = fish.minCm + (int) Math.round((fish.maxCm - fish.minCm) * (0.25 + random.nextDouble() * 0.2));
			double fraction = (double) (order.minCm - fish.minCm) / (fish.maxCm - fish.minCm);
			double each = fish.value * (0.5 + fraction) * FishMarket.PRICE_SCALE * PREMIUM;
			order.coins = Math.min(perOrderLimit, Math.max(1, Math.round(each * order.count)));
			orders.add(order);
		}
		return orders;
	}
}
