package com.civilcraft.fishing;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Layout;
import com.civilcraft.core.gui.MainMenu;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.fishing.Tackle.Part;
import com.civilcraft.fishing.Tackle.Rig;
import com.civilcraft.fishing.Tackle.Slot;
import com.civilcraft.fishing.Water.Hour;
import com.civilcraft.fishing.Water.Sky;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.Tooltips;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.vfx.Sfx;
import eu.pb4.sgui.api.ClickType;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.Commands;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.jspecify.annotations.Nullable;

/** The tackle on a rod: stored on the stack, read at the moment of a bite, and fitted from the Tackle menu (/tackle). */
public final class Tackles {
	private static final String KEY = "tackle";
	private static final String BAIT = "bait";
	/** How long an angler's sums are reused before the rod is read again. */
	private static final int CACHE_TICKS = 10;

	private record Cached(Tackle.Effects effects, long until) {
	}

	private static final Map<UUID, Cached> CACHE = new HashMap<>();

	private Tackles() {
	}

	public static void init() {
		Tooltips.addSection(Tooltips.STATS + 1, (stack, item, viewer, out) -> {
			Part part = Tackle.byId(item.id());
			if (part != null) {
				out.add(Txt.of("&7Fits: &f" + part.slot.label + " &7| Needs Fishing &f" + part.level));
				out.add(Txt.of("&7" + part.effect()));
			}
		});
		Tooltips.addSection(Tooltips.ABILITIES + 1, (stack, item, viewer, out) -> {
			if (item.kind() != ItemKind.FISHING_ROD) {
				return;
			}
			Rig rig = rigOf(stack);
			if (rig.parts.isEmpty()) {
				out.add(Txt.of("&8Tackle: none fitted (/tackle)"));
				return;
			}
			out.add(Txt.of("&bTackle"));
			rig.parts.forEach((slot, id) -> {
				Part part = Tackle.byId(id);
				if (part != null) {
					out.add(Txt.of("&7" + slot.label + ": &f" + part.name + (slot == Slot.BAIT ? " &7x" + rig.bait : "")));
				}
			});
		});
		MainMenu.add(29, Icon.of(Items.FISHING_ROD).name("&bTackle &7(/tackle)").lore("&7Fit hooks, line, float, sinker and bait", "&7to the rod in your hand"), Tackles::open);
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("tackle").executes(ctx -> {
			open(ctx.getSource().getPlayerOrException());
			return 1;
		})));
	}

	/** The rod in the player's hands, main hand first. */
	public static @Nullable ItemStack rodOf(ServerPlayer player) {
		for (ItemStack stack : new ItemStack[] {player.getMainHandItem(), player.getOffhandItem()}) {
			if (isRod(stack)) {
				return stack;
			}
		}
		return null;
	}

	public static boolean isRod(ItemStack stack) {
		if (stack.is(Items.FISHING_ROD)) {
			return true;
		}
		CustomItem item = CustomItems.of(stack);
		return item != null && item.kind() == ItemKind.FISHING_ROD;
	}

	public static int tierOf(ItemStack rod) {
		CustomItem item = CustomItems.of(rod);
		return item == null ? 0 : item.tier();
	}

	public static Rig rigOf(ItemStack rod) {
		Rig rig = new Rig();
		CompoundTag saved = ItemData.of(rod).extra().getCompoundOrEmpty(KEY);
		for (Slot slot : Slot.values()) {
			String id = saved.getStringOr(slot.name(), "");
			if (!id.isEmpty()) {
				rig.parts.put(slot, id);
			}
		}
		rig.bait = saved.getIntOr(BAIT, 0);
		return rig;
	}

	private static void store(ItemStack rod, Rig rig) {
		ItemData.editExtra(rod, extra -> {
			CompoundTag saved = new CompoundTag();
			rig.parts.forEach((slot, id) -> saved.putString(slot.name(), id));
			if (rig.bait > 0) {
				saved.putInt(BAIT, rig.bait);
			}
			if (saved.isEmpty()) {
				extra.remove(KEY);
			} else {
				extra.put(KEY, saved);
			}
		});
		CACHE.clear();
	}

	/** What the angler's rod adds up to now. Cheap enough to ask every tick. */
	public static Tackle.Effects effects(ServerPlayer player) {
		long now = player.tickCount;
		Cached cached = CACHE.get(player.getUUID());
		if (cached != null && cached.until() > now) {
			return cached.effects();
		}
		Tackle.Effects fresh = Tackle.Effects.NONE;
		ItemStack rod = rodOf(player);
		if (rod != null) {
			ServerLevel level = player.level();
			fresh = Tackle.effects(rigOf(rod), tierOf(rod), Skills.level(player, Skill.FISHING), Hour.of(level.getOverworldClockTime()), Sky.of(level.isRaining(), level.isThundering()));
		}
		CACHE.put(player.getUUID(), new Cached(fresh, now + CACHE_TICKS));
		return fresh;
	}

	/** One piece of bait is used up by a catch. */
	public static void useBait(ServerPlayer player) {
		ItemStack rod = rodOf(player);
		if (rod == null) {
			return;
		}
		Rig rig = rigOf(rod);
		if (rig.bait <= 0 || rig.get(Slot.BAIT) == null) {
			return;
		}
		rig.bait--;
		if (rig.bait == 0) {
			rig.parts.remove(Slot.BAIT);
			Txt.actionBar(player, "&7Out of bait.");
		}
		store(rod, rig);
	}

	/** Puts a part from the pack on the rod. Returns why not, or null when it went on. */
	static @Nullable String fit(ServerPlayer player, ItemStack rod, Part part) {
		String refusal = Tackle.refusal(part, tierOf(rod), Skills.level(player, Skill.FISHING));
		if (refusal != null) {
			return refusal;
		}
		int have = count(player, part.id);
		if (have <= 0) {
			return "You have none of those.";
		}
		Rig rig = rigOf(rod);
		String old = rig.get(part.slot);
		int oldBait = rig.bait;
		int take = part.slot == Slot.BAIT ? Math.min(have, Tackle.BAIT_CAPACITY - (part.id.equals(old) ? rig.bait : 0)) : 1;
		if (take <= 0) {
			return "The rod holds no more of that.";
		}
		remove(player, part.id, take);
		if (part.slot == Slot.BAIT && part.id.equals(old)) {
			rig.bait += take;
		} else {
			if (old != null) {
				giveBack(player, old, part.slot == Slot.BAIT ? oldBait : 1);
			}
			rig.bait = part.slot == Slot.BAIT ? take : rig.bait;
		}
		rig.parts.put(part.slot, part.id);
		store(rod, rig);
		return null;
	}

	/** Takes whatever is in a slot back off the rod. */
	static void strip(ServerPlayer player, ItemStack rod, Slot slot) {
		Rig rig = rigOf(rod);
		String old = rig.parts.remove(slot);
		if (old != null) {
			giveBack(player, old, slot == Slot.BAIT ? rig.bait : 1);
		}
		if (slot == Slot.BAIT) {
			rig.bait = 0;
		}
		store(rod, rig);
	}

	private static void giveBack(ServerPlayer player, String id, int count) {
		for (int left = count; left > 0;) {
			ItemStack stack = CustomItems.resolve(id, Math.min(left, 64));
			left -= stack.getCount();
			Gathering.give(player, stack);
		}
	}

	private static int count(ServerPlayer player, String id) {
		int total = 0;
		for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
			ItemStack stack = player.getInventory().getItem(i);
			total += id.equals(CustomItems.idOf(stack)) && stack.getComponentsPatch().isEmpty() ? stack.getCount() : 0;
		}
		return total;
	}

	private static void remove(ServerPlayer player, String id, int count) {
		int left = count;
		for (int i = 0; i < player.getInventory().getContainerSize() && left > 0; i++) {
			ItemStack stack = player.getInventory().getItem(i);
			if (id.equals(CustomItems.idOf(stack)) && stack.getComponentsPatch().isEmpty()) {
				int take = Math.min(left, stack.getCount());
				stack.shrink(take);
				left -= take;
			}
		}
	}

	public static void open(ServerPlayer player) {
		if (rodOf(player) == null) {
			Txt.send(player, "&cHold a fishing rod to change its tackle.");
			return;
		}
		new Rod(player).open();
	}

	private static final class Rod extends Menu {
		Rod(ServerPlayer player) {
			super(player, "&8Tackle", 3);
		}

		@Override
		protected void draw() {
			ItemStack rod = rodOf(player);
			if (rod == null) {
				player.closeContainer();
				return;
			}
			int tier = tierOf(rod);
			Rig rig = rigOf(rod);
			set(4, Icon.of(rod.copy()).lore("&7Rod tier &f" + tier, "&7Fitted parts add to the rod's own stats."));
			int[] slots = Layout.row(1, Slot.values().length);
			for (int i = 0; i < slots.length; i++) {
				Slot slot = Slot.values()[i];
				if (!Tackle.slots(tier).contains(slot)) {
					set(slots[i], Icon.of(Items.BARRIER).name("&8" + slot.label).lore("&7This rod has no " + slot.label.toLowerCase(java.util.Locale.ROOT) + " fitting.", "&7A better rod has."));
					continue;
				}
				String id = rig.get(slot);
				Part part = Tackle.byId(id);
				Icon icon = part == null ? Icon.of(Items.STRING).name("&7" + slot.label + ": empty").lore("&eClick to fit one")
					: Icon.of(CustomItems.resolve(part.id, 1)).name("&f" + part.name + (slot == Slot.BAIT ? " &7x" + rig.bait : "")).lore("&7" + part.effect(), "", "&eClick to change");
				set(slots[i], icon, () -> new Parts(player, slot).open());
			}
		}
	}

	private record Option(@Nullable Part part, int have) {
	}

	private static final class Parts extends PagedMenu<Option> {
		private final Slot slot;

		Parts(ServerPlayer player, Slot slot) {
			super(player, "&8Fit " + slot.label.toLowerCase(java.util.Locale.ROOT));
			this.slot = slot;
		}

		@Override
		protected List<Option> entries() {
			List<Option> options = new ArrayList<>();
			ItemStack rod = rodOf(player);
			if (rod != null && rigOf(rod).get(slot) != null) {
				options.add(new Option(null, 0));
			}
			Map<String, Integer> carried = new LinkedHashMap<>();
			for (Part part : Tackle.all()) {
				if (part.slot == slot) {
					carried.put(part.id, count(player, part.id));
				}
			}
			carried.forEach((id, have) -> {
				if (have > 0) {
					options.add(new Option(Tackle.byId(id), have));
				}
			});
			return options;
		}

		@Override
		protected String emptyText() {
			return "&7You carry no " + slot.label.toLowerCase(java.util.Locale.ROOT) + " parts";
		}

		@Override
		protected Icon icon(Option option) {
			if (option.part() == null) {
				return Icon.of(Items.BARRIER).name("&cTake it off").lore("&7The part goes back in your pack.");
			}
			Part part = option.part();
			ItemStack rod = rodOf(player);
			String why = rod == null ? null : Tackle.refusal(part, tierOf(rod), Skills.level(player, Skill.FISHING));
			return Icon.of(CustomItems.resolve(part.id, 1)).name("&f" + part.name).count(Math.min(64, option.have()))
				.lore("&7" + part.effect(), "&7You carry &f" + option.have(), "", why == null ? "&eClick to fit" : "&c" + why);
		}

		@Override
		protected void clicked(Option option, ClickType click) {
			ItemStack rod = rodOf(player);
			if (rod == null) {
				player.closeContainer();
				return;
			}
			if (option.part() == null) {
				strip(player, rod, slot);
			} else {
				String why = fit(player, rod, option.part());
				if (why != null) {
					Txt.actionBar(player, "&c" + why);
					return;
				}
				Sfx.playTo(player, SoundEvents.FISHING_BOBBER_RETRIEVE, 0.8f, 1.2f);
			}
			back();
		}
	}
}
