package com.civilcraft.economy.shop;

import com.civilcraft.core.Tester;
import com.civilcraft.economy.bazaar.Products;
import com.civilcraft.economy.shop.ShopCatalog.Category;
import com.civilcraft.economy.shop.ShopCatalog.Entry;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.Recipes;
import com.civilcraft.items.Source;
import com.civilcraft.items.gate.Gate;
import com.civilcraft.research.Research;
import com.civilcraft.research.ResearchNode;
import com.civilcraft.research.ResearchTree;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyLog;
import com.civilcraft.world.copies.Kit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/**
 * Everything the stores sell beyond the short list of basics in {@link ShopCatalog}, at a price worked out from what the
 * code already knows an item is worth, never typed in by hand.
 *
 * <p>An item's worth is the larger of what the stores pay for it, what its cheapest recipe puts in ({@link StoreCosts}
 * for store goods, the recipes of the mod and the shape of vanilla tools for the rest), its Bazaar base price and a
 * small floor. The store price is {@link #MULTIPLE} times that worth, and never below a minimum for its rarity that
 * runs from the low thousands to tens of millions. What nothing makes, the drops of bosses and the like, is priced from its
 * rarity, where it comes from and how deep, so it is the dearest of its rarity. Crafting, fighting and trading stay far
 * cheaper than buying, and what the stores pay back is a small slice of the price.
 *
 * <p>Items that are not goods are left out with a reason ({@link #excluded}). What an item needs to be used is not
 * skipped by buying it: {@link #lock} holds it back until its research, skill and copy are met.
 */
public final class StoreList {
	/** What the store charges, as a multiple of what an item is worth. */
	public static final int MULTIPLE = 12;

	/** The kinds of goods the shelves can be narrowed to. */
	public enum Type {
		BLOCKS("Blocks"),
		MATERIALS("Materials"),
		WEAPONS("Weapons"),
		TOOLS("Tools"),
		ARMOUR("Armour"),
		CHARMS("Charms and pets"),
		CONSUMABLES("Food and consumables");

		public final String label;

		Type(String label) {
			this.label = label;
		}
	}

	/** Lowest price of a mod item by rarity: common, uncommon, rare, epic, legendary, mythic, sovereign. */
	static final long[] CUSTOM_FLOOR = {2_000, 8_000, 40_000, 250_000, 1_500_000, 8_000_000, 40_000_000};
	/** Lowest price of a vanilla item by its own rarity: common, uncommon, rare, epic. */
	static final long[] VANILLA_FLOOR = {40, 600, 8_000, 120_000};
	private static final double CEILING = 2_000_000_000d;
	private static final int PASSES = 80;
	private static final String[] TOOL_SUFFIX = {"_pickaxe", "_axe", "_shovel", "_hoe", "shears", "fishing_rod", "flint_and_steel", "brush"};
	private static final String[] WEAPON_SUFFIX = {"_sword", "_spear", "mace", "trident", "bow", "crossbow"};
	private static final String[] ARMOUR_SUFFIX = {"_helmet", "_chestplate", "_leggings", "_boots", "_horse_armor", "shield", "elytra"};

	/** Mod items that are not for sale, each with the reason. Placed machines, pets' auction lots and the like are ruled out by kind and source below. */
	private static final Map<String, String> EXCLUDED_CUSTOM = new LinkedHashMap<>();
	/** Vanilla items left out, beyond the operator items and spawn eggs that {@link DerivedPrices} already refuses. */
	private static final Set<String> EXCLUDED_VANILLA = Set.of("minecraft:potion", "minecraft:splash_potion", "minecraft:lingering_potion",
		"minecraft:tipped_arrow", "minecraft:enchanted_book", "minecraft:ominous_bottle", "minecraft:suspicious_stew", "minecraft:goat_horn",
		"minecraft:firework_star");

	static {
		EXCLUDED_CUSTOM.put("hunt_token", "Hunt currency, only ever handed out by the Hunt");
		EXCLUDED_CUSTOM.put("credit_note", "A voucher that holds coins of its own");
		EXCLUDED_CUSTOM.put("dropped_backpack", "Holds the pack of somebody who fell");
		EXCLUDED_CUSTOM.put("trade_goods", "Cargo handed over to the settlement, not a good");
		EXCLUDED_CUSTOM.put("copy_fragment", "One per copy for each player, and taking it in is permanent");
		for (String skin : new String[] {"understudy_carapace", "understudy_greaves", "understudy_treads"}) {
			EXCLUDED_CUSTOM.put(skin, "Worn by a mob as a skin and never issued");
		}
	}

	/** One built list: the worths, the prices and the lookups the menus and tests need. */
	private record Built(Map<String, Double> worth, Map<String, Double> made, Map<String, Long> prices, Map<String, String> excluded,
		Map<String, Copy> copies, Map<String, Type> types, List<Entry> entries) {
	}

	private static @Nullable Built built;
	private static int builtItems = -1;
	private static int builtRecipes = -1;
	private static int builtCopies = -1;
	private static final Map<String, String> NAMES = new ConcurrentHashMap<>();

	private StoreList() {
	}

	// the answers

	/** The coins the stores charge for one, or 0 when this list does not sell it (left out, or in {@link ShopCatalog}). */
	public static long price(String id) {
		return build().prices().getOrDefault(id, 0L);
	}

	/** What the stores charge for one by any means: the catalog's own price where it sells the item, else {@link #price}. */
	public static long buyPrice(String id) {
		Entry entry = ShopCatalog.find(id);
		if (entry != null && entry.sold()) {
			return Math.ceilDiv(entry.buy(), (long) entry.per());
		}
		return price(id);
	}

	/** Why the item is not for sale, or null when it is (or the catalog sells it). */
	public static @Nullable String excluded(String id) {
		return build().excluded().get(id);
	}

	/** What the item is worth before the multiple, for the checks. 0 for an id that is not a good. */
	static double worth(String id) {
		return build().worth().getOrDefault(id, 0d);
	}

	/** What the cheapest recipe puts in per item made, counted in worth, or 0 when nothing makes it. */
	static double makeCost(String id) {
		return build().made().getOrDefault(id, 0d);
	}

	/** Every id the list looked at, sold or not. */
	static Set<String> universe() {
		return build().worth().keySet();
	}

	/** The copy an item is made in or found in, or null for anything else. */
	public static @Nullable Copy copyOf(String id) {
		return build().copies().get(id);
	}

	/** The rows of this shelf, or of every shelf when {@code category} is null. The same list every time, shared. */
	public static List<Entry> entries(@Nullable Category category) {
		List<Entry> all = build().entries();
		return category == null ? all : all.stream().filter(entry -> entry.category() == category).toList();
	}

	/** The lower case name of an item for searching. */
	public static String searchName(String id) {
		return NAMES.computeIfAbsent(id, key -> Selling.name(key).toLowerCase(Locale.ROOT));
	}

	/** The kind of goods an item is, from the list when it is on it. */
	public static Type type(String id) {
		Type known = build().types().get(id);
		return known != null ? known : typeOf(id);
	}

	static Type typeOf(String id) {
		CustomItem custom = CustomItems.find(id);
		if (custom != null) {
			return typeOf(custom.kind());
		}
		Item item = vanilla(id);
		if (item == null) {
			return Type.MATERIALS;
		}
		String path = BuiltInRegistries.ITEM.getKey(item).getPath();
		if (item instanceof BlockItem) {
			return Type.BLOCKS;
		}
		if (endsWithAny(path, ARMOUR_SUFFIX)) {
			return Type.ARMOUR;
		}
		if (endsWithAny(path, WEAPON_SUFFIX)) {
			return Type.WEAPONS;
		}
		if (endsWithAny(path, TOOL_SUFFIX)) {
			return Type.TOOLS;
		}
		return new ItemStack(item).has(DataComponents.FOOD) ? Type.CONSUMABLES : Type.MATERIALS;
	}

	static Type typeOf(ItemKind kind) {
		return switch (kind) {
			case MATERIAL, STATION -> Type.MATERIALS;
			case SWORD, DAGGER, SPEAR, AXE, MACE, BOW, STAFF -> Type.WEAPONS;
			case PICKAXE, TOOL_AXE, HOE, SHOVEL, FISHING_ROD -> Type.TOOLS;
			case HELMET, CHESTPLATE, LEGGINGS, BOOTS -> Type.ARMOUR;
			case RELIC, PET -> Type.CHARMS;
			case CONSUMABLE -> Type.CONSUMABLES;
		};
	}

	// what holds a purchase back

	/**
	 * Why this player may not buy the item yet, or null. Buying never skips what using the item asks for: the research node
	 * that opens it, the skill level its tier needs, and for what is made in a copy, having reached that copy.
	 */
	public static @Nullable String lock(ServerPlayer player, String id) {
		if (Tester.isActive(player) || player.isCreative()) {
			return null;
		}
		Copy copy = copyOf(id);
		ResearchNode node = ResearchTree.nodeForItem(id);
		String use = null;
		try {
			use = Gate.why(player, CustomItems.resolve(id, 1));
		} catch (IllegalArgumentException unknown) {
			// Not an item the game knows, so nothing holds it back beyond the rest.
		}
		return reason(copy == null ? null : copy.label, copy == null || CopyLog.isOpen(player, copy),
			node == null ? null : node.name(), node == null || Research.unlocked(player, node.id()), use);
	}

	/** The words for what holds a purchase back, copy first, then research, then the skill. Null when nothing does. */
	public static @Nullable String reason(@Nullable String copyNumber, boolean copyOpen, @Nullable String nodeName, boolean researched, @Nullable String useWhy) {
		if (copyNumber != null && !copyOpen) {
			return "Reach copy " + copyNumber + " first.";
		}
		if (nodeName != null && !researched) {
			return "Research " + nodeName + " first.";
		}
		return useWhy;
	}

	// building the list

	private static synchronized Built build() {
		int items = CustomItems.all().size();
		int recipes = Recipes.all().size();
		int copies = Kit.entries().isEmpty() ? 0 : Kit.entries().size() * 31 + System.identityHashCode(Kit.entries().getFirst().copy());
		if (built == null || items != builtItems || recipes != builtRecipes || copies != builtCopies) {
			built = work();
			builtItems = items;
			builtRecipes = recipes;
			builtCopies = copies;
			NAMES.clear();
		}
		return built;
	}

	private static Built work() {
		Set<String> ids = new LinkedHashSet<>();
		for (CustomItem item : CustomItems.all()) {
			ids.add(item.id());
		}
		for (Item item : BuiltInRegistries.ITEM) {
			Identifier key = BuiltInRegistries.ITEM.getKey(item);
			if (key.getNamespace().equals("minecraft") && CustomItems.of(new ItemStack(item)) == null) {
				ids.add(key.toString());
			}
		}
		Map<String, String> excluded = new HashMap<>();
		for (String id : ids) {
			Entry catalog = ShopCatalog.find(id);
			String why = catalog != null && catalog.sold() ? null : leftOut(id);
			if (why != null) {
				excluded.put(id, why);
			}
		}

		List<StoreCosts.Make> makes = new ArrayList<>(StoreCosts.all());
		makes.addAll(gearMakes());
		Map<String, List<StoreCosts.Make>> byOut = new HashMap<>();
		for (StoreCosts.Make make : makes) {
			byOut.computeIfAbsent(make.out(), key -> new ArrayList<>()).add(make);
		}

		Map<String, Long> bazaar = new HashMap<>();
		for (Products.Product product : Products.all()) {
			bazaar.put(product.id(), product.base());
		}
		Map<String, Double> worth = new HashMap<>();
		for (String id : ids) {
			worth.put(id, leaf(id, bazaar));
		}
		Map<String, Double> made = new HashMap<>();
		boolean changed = true;
		for (int pass = 0; changed && pass < PASSES; pass++) {
			changed = false;
			for (String id : ids) {
				double cheapest = cheapestMake(byOut.get(id), worth);
				if (cheapest > 0) {
					made.put(id, cheapest);
					if (cheapest > worth.get(id) + 1e-9) {
						worth.put(id, Math.min(cheapest, CEILING / MULTIPLE));
						changed = true;
					}
				}
			}
		}

		Map<String, Copy> copies = new HashMap<>();
		for (Kit.Entry entry : Kit.entries()) {
			copies.put(entry.id(), entry.copy());
		}
		Map<String, Long> prices = new LinkedHashMap<>();
		Map<String, Type> types = new HashMap<>();
		List<Entry> entries = new ArrayList<>();
		for (String id : ids) {
			Entry catalog = ShopCatalog.find(id);
			if (excluded.containsKey(id) || catalog != null && catalog.sold()) {
				continue;
			}
			long price = priced(id, worth.get(id), made.containsKey(id), copies.get(id));
			prices.put(id, price);
			types.put(id, typeOf(id));
			if (!ItemDiscovery.isEnchanted(id)) {
				entries.add(new Entry(shelfOf(id), id, Shop.baseSellPrice(id), price, 1));
			}
		}
		entries.sort(Comparator.comparing((Entry entry) -> types.get(entry.id())).thenComparingLong(Entry::buy).thenComparing(Entry::id));
		return new Built(worth, made, prices, excluded, copies, types, List.copyOf(entries));
	}

	/** What nothing is made from: the stores' own price for it, its Bazaar base and a floor of a coin. */
	private static double leaf(String id, Map<String, Long> bazaar) {
		double base = Math.max(1, Math.max(Shop.baseSellPrice(id), DerivedPrices.floor(id)));
		Double store = StoreCosts.cost(id);
		if (store != null) {
			base = Math.max(base, store);
		}
		return Math.max(base, bazaar.getOrDefault(id, 0L));
	}

	private static double cheapestMake(@Nullable List<StoreCosts.Make> makes, Map<String, Double> worth) {
		if (makes == null) {
			return 0;
		}
		double cheapest = 0;
		for (StoreCosts.Make make : makes) {
			double total = 0;
			boolean known = make.outCount() > 0;
			for (Map.Entry<String, Integer> input : make.in().entrySet()) {
				Double each = worth.get(input.getKey());
				if (each == null) {
					known = false;
					break;
				}
				total += each * input.getValue();
			}
			if (known && total > 0 && (cheapest == 0 || total / make.outCount() < cheapest)) {
				cheapest = total / make.outCount();
			}
		}
		return cheapest;
	}

	private static long priced(String id, double worth, boolean made, @Nullable Copy copy) {
		CustomItem custom = CustomItems.find(id);
		double floor;
		if (custom != null) {
			floor = CUSTOM_FLOOR[Math.min(custom.rarity().ordinal(), CUSTOM_FLOOR.length - 1)];
			if (!made) {
				floor *= sourceFactor(custom.source()) * (copy != null ? Math.max(1, 1 + 2 * copy.depth()) : 1 + 0.2 * custom.tier());
			}
		} else {
			Item item = vanilla(id);
			int rarity = item == null ? 0 : new ItemStack(item).getRarity().ordinal();
			floor = VANILLA_FLOOR[Math.min(rarity, VANILLA_FLOOR.length - 1)];
		}
		return nice(Math.min(CEILING, Math.max(MULTIPLE * worth, floor)));
	}

	/** What a thing nobody makes is worth more for where it comes from: a boss's part above a slayer's above a drop. */
	private static double sourceFactor(Source source) {
		return switch (source) {
			case BOSS -> 3;
			case SLAYER -> 2;
			case MOB_DROP, FISHING, EVENT -> 1.5;
			default -> 1;
		};
	}

	/** Rounds up to three significant figures, so a price reads as a price. */
	static long nice(double value) {
		long whole = (long) Math.ceil(value);
		if (whole < 1_000) {
			return Math.max(1, whole);
		}
		long unit = 1;
		for (long rest = whole; rest >= 1_000; rest /= 10) {
			unit *= 10;
		}
		return Math.ceilDiv(whole, unit) * unit;
	}

	private static @Nullable String leftOut(String id) {
		CustomItem custom = CustomItems.find(id);
		if (custom == null) {
			if (!id.startsWith("minecraft:")) {
				return "Not an item of this game";
			}
			if (DerivedPrices.refused(id)) {
				return "An operator or creative item";
			}
			if (EXCLUDED_VANILLA.contains(id) || id.startsWith("minecraft:infested_") || id.endsWith("_spawn_egg")) {
				return "Its plain form is not a good: it needs contents, a mob or a state of its own";
			}
			return null;
		}
		String reason = EXCLUDED_CUSTOM.get(id);
		if (reason != null) {
			return reason;
		}
		if (custom.kind() == ItemKind.STATION) {
			return "A placed machine or stone holds state of its own";
		}
		if (custom.source() == Source.AUCTION) {
			return "Only ever sold at auction";
		}
		return null;
	}

	/** Names of the ids the list leaves out on purpose, for the checks. */
	static Map<String, String> customExclusions() {
		return EXCLUDED_CUSTOM;
	}

	// shelves

	private static Category shelfOf(String id) {
		CustomItem custom = CustomItems.find(id);
		if (custom == null) {
			return switch (typeOf(id)) {
				case CONSUMABLES -> Category.FOOD;
				case TOOLS, WEAPONS, ARMOUR -> Category.TOOLS;
				default -> Category.BUILDING;
			};
		}
		switch (custom.kind()) {
			case PICKAXE, SHOVEL -> {
				return Category.MINING;
			}
			case HOE -> {
				return Category.FARMING;
			}
			case TOOL_AXE -> {
				return Category.FORAGING;
			}
			case FISHING_ROD -> {
				return Category.FISHING;
			}
			case SWORD, DAGGER, SPEAR, AXE, MACE, BOW, STAFF -> {
				return Category.MOB_DROPS;
			}
			case HELMET, CHESTPLATE, LEGGINGS, BOOTS, RELIC, PET -> {
				return Category.TOOLS;
			}
			case CONSUMABLE -> {
				return Category.FOOD;
			}
			default -> {
			}
		}
		return switch (custom.source()) {
			case MOB_DROP, SLAYER, BOSS -> Category.MOB_DROPS;
			case FISHING -> Category.FISHING;
			case EVENT -> Category.MINING;
			default -> fromParts(id);
		};
	}

	/** The shelf of the first thing the item is made from that a shelf already holds. */
	private static Category fromParts(String id) {
		for (var recipe : Recipes.byResult(id)) {
			for (var ingredient : recipe.ingredients()) {
				Entry raw = ShopCatalog.find(ingredient.id());
				if (raw != null) {
					return raw.category();
				}
			}
		}
		return Category.BUILDING;
	}

	// vanilla

	private static @Nullable Item vanilla(String id) {
		if (!id.startsWith("minecraft:")) {
			return null;
		}
		return BuiltInRegistries.ITEM.getOptional(Identifier.parse(id)).orElse(null);
	}

	private static boolean endsWithAny(String path, String[] suffixes) {
		for (String suffix : suffixes) {
			if (path.endsWith(suffix)) {
				return true;
			}
		}
		return false;
	}

	/**
	 * The shape of vanilla tools and armour, which the game's own recipe book is closed to this code: what each piece
	 * takes of its material. Netherite gear is the diamond piece and an ingot.
	 */
	private static List<StoreCosts.Make> gearMakes() {
		List<StoreCosts.Make> makes = new ArrayList<>();
		String[][] materials = {{"wooden", "oak_planks"}, {"stone", "cobblestone"}, {"iron", "iron_ingot"}, {"golden", "gold_ingot"}, {"diamond", "diamond"}};
		Object[][] tools = {{"sword", 2, 1}, {"pickaxe", 3, 2}, {"axe", 3, 2}, {"shovel", 1, 2}, {"hoe", 2, 2}};
		for (String[] material : materials) {
			for (Object[] tool : tools) {
				makes.add(make(material[0] + "_" + tool[0], (int) tool[1], material[1], (int) tool[2]));
			}
		}
		for (Object[] tool : tools) {
			makes.add(upgraded("netherite_" + tool[0], "diamond_" + tool[0]));
		}
		Object[][] armour = {{"helmet", 5}, {"chestplate", 8}, {"leggings", 7}, {"boots", 4}};
		String[][] worn = {{"leather", "leather"}, {"iron", "iron_ingot"}, {"golden", "gold_ingot"}, {"diamond", "diamond"}};
		for (String[] material : worn) {
			for (Object[] piece : armour) {
				makes.add(make(material[0] + "_" + piece[0], (int) piece[1], material[1], 0));
			}
		}
		for (Object[] piece : armour) {
			makes.add(upgraded("netherite_" + piece[0], "diamond_" + piece[0]));
		}
		makes.add(new StoreCosts.Make("minecraft:shield", 1, Map.of("minecraft:oak_planks", 6, "minecraft:iron_ingot", 1)));
		makes.add(new StoreCosts.Make("minecraft:bow", 1, Map.of("minecraft:stick", 3, "minecraft:string", 3)));
		makes.add(new StoreCosts.Make("minecraft:crossbow", 1, Map.of("minecraft:stick", 3, "minecraft:string", 2, "minecraft:iron_ingot", 1, "minecraft:tripwire_hook", 1)));
		makes.add(new StoreCosts.Make("minecraft:shears", 1, Map.of("minecraft:iron_ingot", 2)));
		makes.add(new StoreCosts.Make("minecraft:bucket", 1, Map.of("minecraft:iron_ingot", 3)));
		makes.add(new StoreCosts.Make("minecraft:tripwire_hook", 2, Map.of("minecraft:iron_ingot", 1, "minecraft:stick", 1, "minecraft:oak_planks", 1)));
		return makes;
	}

	/** {@code count} of a material and {@code sticks} sticks make one piece. */
	private static StoreCosts.Make make(String out, int count, String material, int sticks) {
		Map<String, Integer> in = new LinkedHashMap<>();
		in.put("minecraft:" + material, count);
		if (sticks > 0) {
			in.put("minecraft:stick", sticks);
		}
		return new StoreCosts.Make("minecraft:" + out, 1, in);
	}

	/** A netherite piece is the diamond piece and an ingot. */
	private static StoreCosts.Make upgraded(String out, String piece) {
		return new StoreCosts.Make("minecraft:" + out, 1, Map.of("minecraft:" + piece, 1, "minecraft:netherite_ingot", 1));
	}
}
