package com.civilcraft.core.death;

import com.civilcraft.bedrock.Platform;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.economy.auction.StackCodec;
import com.civilcraft.items.CustomItems;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.FallenPacks;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Predicate;
import eu.pb4.sgui.api.SguiUtils;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * What a death to the world costs. A player killed by a mob, a fall or anything else that is not another player chooses on
 * waking: let everything they carried go where they fell and keep their coins, or pay a quarter of their purse and a tenth of
 * their bank to wake with all of it. A Restore Point talisman, when it is ready, makes that choice for free. Deaths at another
 * player's hand keep their old rules. Until the choice is made the things are held here, saved to disk, so a crash or a quit
 * loses nothing; one not made in {@link #DECIDE_SECONDS} lets the things go.
 */
public final class DeathChoice {
	public static final String TALISMAN = "restore_point";
	/** 3 hours, 33 minutes, 33 seconds and 33 milliseconds. */
	public static final long TALISMAN_COOLDOWN_MS = ((3 * 60 + 33) * 60 + 33) * 1000L + 33;
	public static final int PURSE_PERCENT = 25;
	public static final int BANK_PERCENT = 10;
	static final int DECIDE_SECONDS = 180;
	/** Ticks after waking before the question is first tried, and after joining. A Bedrock client gets more. */
	static final int WAKE_TICKS = 10;
	static final int JOIN_TICKS = 40;

	/** One death's things, waiting on the choice. */
	static final class Pending {
		String dimension;
		double x, y, z;
		boolean copy;
		/** Equipment slot name or inventory index, to the stack as text. */
		Map<String, String> items = new LinkedHashMap<>();
		/** True when the talisman paid: everything comes back on waking with no question. */
		boolean free;
		long at;
		/** When the question first reached the player, in milliseconds. 0 until it has. Their time to answer runs from here. */
		long shown;
	}

	static final class Data {
		Map<String, Pending> pending = new HashMap<>();
		Map<String, Long> talismanReady = new HashMap<>();
	}

	private static final JsonStore<Data> STORE = JsonStore.open("death_choices.json", Data.class, Data::new);
	private static final EquipmentSlot[] WORN = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET, EquipmentSlot.OFFHAND};
	/** The players being asked, and where each question stands. */
	private static final Map<UUID, Question> ASKING = new HashMap<>();
	private static final List<Predicate<ItemStack>> LEFT_OUT = new ArrayList<>();

	private DeathChoice() {
	}

	public static void init() {
		ServerPlayerEvents.AFTER_RESPAWN.register((old, player, alive) -> {
			if (!alive) {
				Tasks.later(firstDelay(WAKE_TICKS, Platform.isBedrock(player), Config.get().bedrockDeathDelay), () -> wake(player, false));
			}
		});
		ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> Tasks.later(
			firstDelay(JOIN_TICKS, Platform.isBedrock(handler.player), Config.get().bedrockDeathDelay), () -> wake(handler.player, true)));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> ASKING.clear());
		ServerPlayerEvents.LEAVE.register(player -> ASKING.remove(player.getUUID()));
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("death")
			.then(Commands.literal("keep").executes(ctx -> answer(ctx.getSource().getPlayerOrException(), true)))
			.then(Commands.literal("letgo").executes(ctx -> answer(ctx.getSource().getPlayerOrException(), false)))
			.then(Commands.literal("waypoint")
				.then(Commands.literal("new").executes(ctx -> waypoint(ctx.getSource().getPlayerOrException(), false)))
				.then(Commands.literal("old").executes(ctx -> waypoint(ctx.getSource().getPlayerOrException(), true))))));
		Tasks.every(4, DeathChoice::pump);
		Tasks.every(20, DeathChoice::tick);
		DeathMarks.init();
	}

	/**
	 * Leaves some things out of the question: they are worth nothing and whoever hands them out does it again, so nobody should be asked
	 * to pay for them.
	 */
	public static void leaveOut(Predicate<ItemStack> things) {
		LEFT_OUT.add(things);
	}

	/** Whether the death was at another player's hand, as the game credits it. */
	public static boolean byPlayer(ServerPlayer victim) {
		return victim.getKillCredit() instanceof ServerPlayer killer && killer != victim;
	}

	/**
	 * Called as a player's things are about to fall out of them. For a death to the world they are taken into keeping, so
	 * nothing falls, and true is returned. False leaves the death to the rules it had before.
	 */
	public static boolean dying(ServerPlayer player) {
		ServerLevel level = player.level();
		if (byPlayer(player) || level.getGameRules().get(GameRules.KEEP_INVENTORY) || player.isSpectator() || FallenPacks.onRun(player)) {
			return false;
		}
		Pending pending = new Pending();
		pending.dimension = level.dimension().identifier().toString();
		pending.x = player.getX();
		pending.y = player.getY();
		pending.z = player.getZ();
		pending.copy = Copies.of(level) != null;
		pending.at = System.currentTimeMillis();
		for (EquipmentSlot slot : WORN) {
			ItemStack stack = player.getItemBySlot(slot);
			if (!stack.isEmpty()) {
				hold(pending, slot.getName(), stack);
				player.setItemSlot(slot, ItemStack.EMPTY);
			}
		}
		for (int slot = 0; slot < player.getInventory().getContainerSize(); slot++) {
			ItemStack stack = player.getInventory().getItem(slot);
			if (!stack.isEmpty()) {
				hold(pending, Integer.toString(slot), stack);
				player.getInventory().setItem(slot, ItemStack.EMPTY);
			}
		}
		if (pending.items.isEmpty()) {
			return true;
		}
		pending.free = talismanReady(player, pending);
		STORE.get().pending.put(player.getStringUUID(), pending);
		STORE.markDirty();
		return true;
	}

	private static void hold(Pending pending, String slot, ItemStack stack) {
		if (asksAbout(stack)) {
			pending.items.put(slot, StackCodec.encode(stack));
		}
	}

	static boolean asksAbout(ItemStack stack) {
		return LEFT_OUT.stream().noneMatch(things -> things.test(stack));
	}

	/** Whether a ready Restore Point is among the things, and if so starts its cooldown. */
	private static boolean talismanReady(ServerPlayer player, Pending pending) {
		boolean carried = pending.items.values().stream().anyMatch(text -> TALISMAN.equals(CustomItems.idOf(StackCodec.decode(text))));
		if (!carried) {
			return false;
		}
		long now = System.currentTimeMillis();
		if (now < STORE.get().talismanReady.getOrDefault(player.getStringUUID(), 0L)) {
			return false;
		}
		STORE.get().talismanReady.put(player.getStringUUID(), now + TALISMAN_COOLDOWN_MS);
		return true;
	}

	/** Milliseconds until this player's Restore Point is ready again, or 0. */
	public static long talismanLeft(UUID player) {
		return Math.max(0, STORE.get().talismanReady.getOrDefault(player.toString(), 0L) - System.currentTimeMillis());
	}

	/** Ticks to wait before the first try: Bedrock clients are slower to be ready for a menu, so they wait longer. */
	static int firstDelay(int base, boolean bedrock, int extra) {
		return bedrock ? base + Math.max(0, extra) : base;
	}

	/** Whether the time to answer has run out. It runs from when the question first reached the player; 0 means it has not. */
	static boolean expired(long shownAt, long now, int seconds) {
		return shownAt > 0 && now - shownAt > seconds * 1000L;
	}

	/** On waking or joining: hands back what the talisman paid for, or starts asking. */
	private static void wake(ServerPlayer player, boolean joined) {
		if (player.hasDisconnected() || player.isDeadOrDying()) {
			return;
		}
		Pending pending = STORE.get().pending.get(player.getStringUUID());
		if (pending != null && pending.free) {
			keep(player, pending);
			Txt.send(player, "&dYour Restore Point held. &7You woke with everything. It is ready again in &f" + Txt.time(TALISMAN_COOLDOWN_MS / 1000) + "&7.");
			Sfx.playTo(player, SoundEvents.TOTEM_USE, 0.6f, 1.2f);
			pending = null;
		}
		if (pending != null || DeathMarks.choosing(player)) {
			if (pending != null && joined) {
				// Time spent away is not time spent deciding.
				pending.shown = 0;
				STORE.markDirty();
			}
			ASKING.put(player.getUUID(), new Question(Tasks.tick(), 0));
		}
	}

	/** Every few ticks: tries the menu for anyone who is due it, and sends it again for a Bedrock client that took it and showed nothing. */
	private static void pump() {
		long now = Tasks.tick();
		for (Map.Entry<UUID, Question> entry : new ArrayList<>(ASKING.entrySet())) {
			ServerPlayer player = Tasks.server().getPlayerList().getPlayer(entry.getKey());
			Question question = entry.getValue();
			if (player == null || player.isDeadOrDying() || !asked(player)) {
				ASKING.remove(entry.getKey());
				continue;
			}
			if (question.open() && !(SguiUtils.getCurrentGui(player) instanceof ChoiceMenu)) {
				question.closed(now);
			}
			if (question.due(now)) {
				attempt(player, question, now);
			} else if (question.resend(now, Platform.isBedrock(player))) {
				player.closeContainer();
			}
		}
	}

	/** Whether something is still waiting on this player: their things, or a choice of waypoint. */
	private static boolean asked(ServerPlayer player) {
		return STORE.get().pending.containsKey(player.getStringUUID()) || DeathMarks.choosing(player);
	}

	private static void attempt(ServerPlayer player, Question question, long now) {
		Pending pending = STORE.get().pending.get(player.getStringUUID());
		if (question.tell()) {
			tellCommands(player, pending);
		}
		boolean opened;
		try {
			// The menu has to be open on the server and the player's screen has to be something other than their own pack.
			opened = new ChoiceMenu(player, question).open() && player.containerMenu != player.inventoryMenu;
		} catch (RuntimeException e) {
			opened = false;
		}
		question.attempted(now, opened);
		if (question.startClock() && pending != null && pending.shown == 0) {
			pending.shown = System.currentTimeMillis();
			STORE.markDirty();
		}
		if (question.gaveUp() && pending == null) {
			// Only the waypoint is left to choose and the menu will not show: the new one is kept, as it is for anyone who just clicks Done.
			ASKING.remove(player.getUUID());
			DeathMarks.settle(player);
		}
	}

	/** The same two choices as the menu, as commands, for a player whose menu does not show. */
	private static void tellCommands(ServerPlayer player, @Nullable Pending pending) {
		if (pending != null && !pending.free) {
			long[] fee = fee(player.getUUID());
			Txt.send(player, "&cYou died to the world. &7If the menu does not show, use a command. You have &f" + Txt.time(DECIDE_SECONDS) + "&7.");
			Txt.send(player, "&f/death keep &7pays &6" + Txt.num(fee[0]) + " &7from your purse and &6" + Txt.num(fee[1]) + " &7from your bank and gives everything back.");
			Txt.send(player, "&f/death letgo &7leaves it where you fell. You lose no coins.");
		}
		if (DeathMarks.choosing(player)) {
			Txt.send(player, "&7Two death waypoints: &f/death waypoint new &7keeps this one and &f/death waypoint old &7keeps your last.");
		}
	}

	private static int answer(ServerPlayer player, boolean pay) {
		Pending pending = STORE.get().pending.get(player.getStringUUID());
		if (pending == null || pending.free) {
			Txt.send(player, "&7There is nothing to decide.");
			return 0;
		}
		return settle(player, pay) ? 1 : 0;
	}

	private static int waypoint(ServerPlayer player, boolean old) {
		if (!DeathMarks.choosing(player)) {
			Txt.send(player, "&7There is no waypoint to choose.");
			return 0;
		}
		DeathMarks.pick(player, old);
		if (!STORE.get().pending.containsKey(player.getStringUUID())) {
			finish(player);
		} else {
			Txt.send(player, "&7Noted. It is kept when you choose what happens to your things.");
		}
		return 1;
	}

	/** Pays if asked to and then keeps or lets go. False when the fee could not be paid. */
	private static boolean settle(ServerPlayer player, boolean pay) {
		Pending pending = STORE.get().pending.get(player.getStringUUID());
		if (pending == null) {
			return true;
		}
		if (pay && !pay(player)) {
			Txt.actionBar(player, "&cThat could not be paid.");
			Txt.send(player, "&cThat could not be paid. &7You need the coins in your purse and your bank.");
			return false;
		}
		if (pay) {
			keep(player, pending);
		} else {
			letGo(player, pending);
		}
		Sfx.playTo(player, pay ? SoundEvents.PLAYER_LEVELUP : SoundEvents.SOUL_ESCAPE.value(), 0.6f, 1f);
		finish(player);
		return true;
	}

	/** The question is answered: the waypoint is settled, the player is no longer asked and any question menu is closed. */
	private static void finish(ServerPlayer player) {
		ASKING.remove(player.getUUID());
		DeathMarks.settle(player);
		if (SguiUtils.getCurrentGui(player) instanceof ChoiceMenu menu) {
			menu.answered();
			player.closeContainer();
		}
	}

	private static void tick() {
		long now = System.currentTimeMillis();
		for (Map.Entry<String, Pending> entry : new ArrayList<>(STORE.get().pending.entrySet())) {
			ServerPlayer player = Tasks.server().getPlayerList().getPlayer(UUID.fromString(entry.getKey()));
			if (player == null || player.isDeadOrDying()) {
				continue;
			}
			if (expired(entry.getValue().shown, now, DECIDE_SECONDS) && !entry.getValue().free) {
				letGo(player, entry.getValue());
				Txt.send(player, "&7You did not choose in time, so your things were left where you fell.");
				player.closeContainer();
			}
		}
	}

	/** What keeping everything costs this player now. */
	public static long[] fee(UUID player) {
		return new long[] {Coins.purse(player) * PURSE_PERCENT / 100, Coins.bank(player) * BANK_PERCENT / 100};
	}

	private static boolean pay(ServerPlayer player) {
		long[] fee = fee(player.getUUID());
		UUID id = player.getUUID();
		if (fee[0] > 0 && !Coins.take(id, fee[0], Reason.DEATH, "kept everything on death (purse)")) {
			return false;
		}
		if (fee[1] > 0 && !Coins.takeBank(id, fee[1], Reason.DEATH, "kept everything on death (bank)")) {
			Coins.give(id, fee[0], Reason.DEATH, "refund of a death fee that could not be paid");
			return false;
		}
		Txt.send(player, "&aYou kept everything. &7Paid &6" + Txt.num(fee[0]) + " &7from your purse and &6" + Txt.num(fee[1]) + " &7from your bank.");
		return true;
	}

	/** Puts every held thing back in the slot it came from, or anywhere in the pack when that is taken. */
	private static void keep(ServerPlayer player, Pending pending) {
		STORE.get().pending.remove(player.getStringUUID());
		STORE.markDirty();
		for (Map.Entry<String, String> entry : pending.items.entrySet()) {
			ItemStack stack = StackCodec.decode(entry.getValue());
			if (stack.isEmpty()) {
				continue;
			}
			EquipmentSlot worn = wornSlot(entry.getKey());
			if (worn != null && player.getItemBySlot(worn).isEmpty()) {
				player.setItemSlot(worn, stack);
				continue;
			}
			int slot = worn == null ? Integer.parseInt(entry.getKey()) : -1;
			if (slot >= 0 && slot < player.getInventory().getContainerSize() && player.getInventory().getItem(slot).isEmpty()) {
				player.getInventory().setItem(slot, stack);
			} else if (!player.getInventory().add(stack)) {
				player.spawnAtLocation(player.level(), stack);
			}
		}
	}

	/** Leaves everything where the player fell: a grave in a copy, loose on the ground anywhere else. */
	private static void letGo(ServerPlayer player, Pending pending) {
		STORE.get().pending.remove(player.getStringUUID());
		STORE.markDirty();
		List<ItemStack> stacks = new ArrayList<>();
		pending.items.values().forEach(text -> {
			ItemStack stack = StackCodec.decode(text);
			if (!stack.isEmpty()) {
				stacks.add(stack);
			}
		});
		ServerLevel level = levelOf(pending.dimension);
		if (level == null || stacks.isEmpty()) {
			return;
		}
		if (pending.copy && FallenPacks.bury(player, level, new Vec3(pending.x, pending.y, pending.z), stacks)) {
			return;
		}
		if (pending.y < level.getMinY()) {
			Txt.send(player, "&7What you carried fell out of the world with you.");
			return;
		}
		BlockPos at = BlockPos.containing(pending.x, pending.y, pending.z);
		level.getChunk(at);
		for (ItemStack stack : stacks) {
			ItemEntity drop = new ItemEntity(level, pending.x, pending.y + 0.5, pending.z, stack);
			drop.setDefaultPickUpDelay();
			level.addFreshEntity(drop);
		}
		Txt.send(player, "&7Your things are where you fell, at &f" + at.getX() + " " + at.getY() + " " + at.getZ() + "&7. Your coins are safe.");
	}

	private static @Nullable EquipmentSlot wornSlot(String key) {
		for (EquipmentSlot slot : WORN) {
			if (slot.getName().equals(key)) {
				return slot;
			}
		}
		return null;
	}

	static @Nullable ServerLevel levelOf(String dimension) {
		Identifier id = Identifier.tryParse(dimension);
		return id == null ? null : Tasks.server().getLevel(ResourceKey.create(net.minecraft.core.registries.Registries.DIMENSION, id));
	}

	/** The one question on waking: what happens to the things, and which death waypoint to keep when there are two. */
	private static final class ChoiceMenu extends Menu {
		private final Question question;
		private boolean done;

		ChoiceMenu(ServerPlayer player, Question question) {
			super(player, "&8You died", 3);
			this.question = question;
		}

		void answered() {
			done = true;
		}

		@Override
		protected boolean cornerButtons() {
			return false;
		}

		@Override
		protected void draw() {
			Pending pending = STORE.get().pending.get(player.getStringUUID());
			if (pending != null && !pending.free) {
				long[] fee = fee(player.getUUID());
				set(4, Icon.of(Items.SKELETON_SKULL).name("&cYou died to the world").lore("&7Choose what happens to what you carried.",
					"&7Not choosing in " + DECIDE_SECONDS / 60 + " minutes leaves it where you fell."));
				set(11, Icon.of(Items.BONE).name("&eLet it go").lore("&7Everything you carried stays where you fell.",
					pending.copy ? "&7In a copy it waits in your grave." : "&7Get there before it is gone.", "&aYou lose no coins."), () -> choose(false));
				set(15, Icon.of(Items.GOLD_INGOT).name("&6Pay to keep everything").lore("&7Wake with all of it.",
					"&7Costs &6" + Txt.num(fee[0]) + " &7(" + PURSE_PERCENT + "% of your purse)", "&7and &6" + Txt.num(fee[1]) + " &7(" + BANK_PERCENT + "% of your bank)."),
					() -> choose(true));
			}
			if (DeathMarks.choosing(player)) {
				DeathMarks.Mark old = DeathMarks.kept(player);
				DeathMarks.Mark fresh = DeathMarks.candidate(player);
				boolean keepOld = DeathMarks.keepingOld(player);
				set(20, Icon.of(keepOld ? Items.MAP : Items.FILLED_MAP).name((keepOld ? "&7" : "&a") + "Waypoint to this death").lore(DeathMarks.describe(fresh),
					keepOld ? "&7Click to keep this one." : "&aKept."), () -> {
						DeathMarks.pick(player, false);
						draw();
					});
				set(24, Icon.of(keepOld ? Items.FILLED_MAP : Items.MAP).name((keepOld ? "&a" : "&7") + "Waypoint to your last death").lore(DeathMarks.describe(old),
					keepOld ? "&aKept." : "&7Click to keep this one."), () -> {
						DeathMarks.pick(player, true);
						draw();
					});
				if (pending == null || pending.free) {
					set(22, Icon.of(Items.EMERALD).name("&aDone"), () -> {
						done = true;
						DeathMarks.settle(player);
						player.closeContainer();
					});
				}
			}
		}

		private void choose(boolean pay) {
			question.touched();
			if (STORE.get().pending.get(player.getStringUUID()) == null) {
				player.closeContainer();
				return;
			}
			settle(player, pay);
		}

		@Override
		public void onRemoved() {
			super.onRemoved();
			// Closing the window with no answer only means the question is tried again.
			if (!done && !player.hasDisconnected() && ASKING.get(player.getUUID()) == question) {
				question.closed(Tasks.tick());
			}
		}
	}
}
