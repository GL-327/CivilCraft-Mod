package com.civilcraft.fishing;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.MainMenu;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItems;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.vfx.Sfx;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.Commands;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.Items;

/** The angler log: every species, what is known about it, and the rewards for filling pages in. Opened with /fishlog. */
public final class FishLog {
	private FishLog() {
	}

	public static void init() {
		MainMenu.add(28, Icon.of(Items.WRITABLE_BOOK).name("&bFishing Records &7(/fishlog)").lore("&7Every fish you have caught, your best of each", "&7and rewards for filling in the log"), FishLog::open);
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> {
			for (String name : new String[] {"fishlog", "anglerlog"}) {
				dispatcher.register(Commands.literal(name).executes(ctx -> {
					open(ctx.getSource().getPlayerOrException());
					return 1;
				}));
			}
		});
	}

	public static void open(ServerPlayer player) {
		new Pages(player).open();
	}

	/** Pays a reward if it is earned and not yet paid. Returns whether it paid. */
	static boolean claim(ServerPlayer player, LogRewards.Reward reward) {
		AnglerBook book = Catches.book(player);
		if (!LogRewards.earned(book, reward) || !book.claimed.add(reward.id())) {
			return false;
		}
		Profiles.of(player).markDirty();
		if (reward.coins() > 0) {
			Coins.give(player.getUUID(), reward.coins(), Reason.FISHING, "Angler log: " + reward.name());
		}
		if (reward.xp() > 0) {
			Skills.addXp(player, Skill.FISHING, reward.xp());
		}
		if (reward.item() != null && CustomItems.exists(reward.item())) {
			Gathering.give(player, CustomItems.resolve(reward.item(), reward.itemCount()));
		}
		Txt.send(player, "&bAngler log: &f" + reward.name() + " &7paid &6" + Txt.num(reward.coins()) + " &7coins" + (reward.item() == null ? "" : " and an item") + ".");
		Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.7f, 1.2f);
		return true;
	}

	/** Tells the player when a reward becomes ready. */
	static void noteReady(ServerPlayer player) {
		int ready = LogRewards.ready(Catches.book(player)).size();
		if (ready > 0) {
			Txt.send(player, "&bThe angler log has " + ready + (ready == 1 ? " reward" : " rewards") + " ready. &7Open it with &e/fishlog&7.");
		}
	}

	private static final class Pages extends PagedMenu<Fish> {
		private final AnglerBook book;
		private boolean rewards;

		Pages(ServerPlayer player) {
			super(player, "&8Fishing records");
			book = Catches.book(player);
		}

		@Override
		protected List<Fish> entries() {
			return FishCatalog.all();
		}

		@Override
		protected List<Tab<Fish>> tabs() {
			List<Tab<Fish>> tabs = new ArrayList<>();
			tabs.add(new Tab<>(Icon.of(Items.NAUTILUS_SHELL).name("&fAll fish"), fish -> true));
			for (LogRewards.Section section : LogRewards.Section.values()) {
				tabs.add(new Tab<>(Icon.of(switch (section) {
					case RIVER -> Items.LILY_PAD;
					case SEA -> Items.COD;
					case WARM -> Items.TROPICAL_FISH;
					case COLD -> Items.SNOWBALL;
					case CAVE -> Items.GLOW_BERRIES;
					case ODD -> Items.ENDER_EYE;
				}).name("&f" + section.label), fish -> LogRewards.Section.of(fish) == section));
			}
			return tabs;
		}

		@Override
		protected void draw() {
			super.draw();
			int ready = LogRewards.ready(book).size();
			set(bottom(1), Icon.of(Items.CHEST).name("&6Rewards").lore("&7Paid once each for filling in the log.", ready > 0 ? "&a" + ready + " ready" : "&8None ready", "", "&eClick to open"), () -> new RewardPages(player).open());
		}

		@Override
		protected Icon icon(Fish fish) {
			int caught = book.caught(fish.id);
			AnglerBook.Entry entry = book.species.get(fish.id);
			List<String> lore = new ArrayList<>();
			String where = fish.habitats().isEmpty() ? "any water" : String.join(", ", fish.habitats().stream().map(h -> h.label.toLowerCase(Locale.ROOT)).sorted().toList());
			lore.add("&7Water: &f" + where);
			if (!fish.hours().isEmpty()) {
				lore.add("&7Bites at: &f" + String.join(", ", fish.hours().stream().map(h -> h.name().toLowerCase(Locale.ROOT)).toList()));
			}
			if (fish.minWarp() > 0) {
				lore.add("&7Needs warp of &f" + fish.minWarp() + "&7 or more");
			}
			if (fish.minCopy() > 0) {
				lore.add("&7Only in the copies");
			}
			if (caught == 0) {
				lore.add("");
				lore.add("&8Not caught yet");
				return Icon.of(Items.INK_SAC).name("&8" + (fish.rarity.ordinal() >= 3 ? "???" : fish.name)).lore(lore);
			}
			lore.add("");
			lore.add("&7Caught: &f" + Txt.num(caught));
			if (entry != null && entry.bestCm > 0) {
				lore.add("&7Longest: &f" + Sizing.length(entry.bestCm));
				lore.add("&7Heaviest: &f" + Sizing.mass(entry.bestGrams));
				if (entry.trophies > 0) {
					lore.add("&6Trophies: " + entry.trophies);
				}
			}
			Icon icon = fish.custom() ? Icon.of(CustomItems.resolve(fish.id, 1)) : Icon.of(FishStack.of(fish, new Sizing.Size(0, 0, 0)));
			return icon.name(String.format("&#%06X", fish.rarity.color()) + fish.name).lore(lore);
		}
	}

	private static final class RewardPages extends PagedMenu<LogRewards.Reward> {
		private final AnglerBook book;

		RewardPages(ServerPlayer player) {
			super(player, "&8Log rewards");
			book = Catches.book(player);
		}

		@Override
		protected List<LogRewards.Reward> entries() {
			return LogRewards.all();
		}

		@Override
		protected Icon icon(LogRewards.Reward reward) {
			boolean paid = book.claimed.contains(reward.id());
			boolean earned = LogRewards.earned(book, reward);
			int[] progress = LogRewards.progress(book, reward);
			List<String> lore = new ArrayList<>();
			lore.add("&7" + reward.describe());
			lore.add("&7Pays: &6" + Txt.num(reward.coins()) + " coins &7and &b" + Txt.num(reward.xp()) + " Fishing XP");
			if (reward.item() != null) {
				lore.add("&7And: &f" + reward.itemCount() + " " + CustomItems.get(reward.item()).name());
			}
			lore.add("");
			lore.add(paid ? "&aPaid" : earned ? "&eClick to collect" : "&7Progress: &f" + progress[0] + " of " + progress[1]);
			return Icon.of(paid ? Items.EMERALD : earned ? Items.GOLD_INGOT : Items.PAPER).name((paid ? "&a" : earned ? "&e" : "&f") + reward.name()).lore(lore);
		}

		@Override
		protected void clicked(LogRewards.Reward reward, eu.pb4.sgui.api.ClickType click) {
			claim(player, reward);
			refresh();
		}
	}
}
