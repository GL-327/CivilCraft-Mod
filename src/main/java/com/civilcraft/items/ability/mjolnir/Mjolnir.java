package com.civilcraft.items.ability.mjolnir;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Perms;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Loss;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.State;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Verdict;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Where;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerChunkEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.entity.decoration.ItemFrame;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The one hammer of the world. Its record is {@code mjolnir.json}: where it is, the id its stack carries and who is worthy. A
 * sweep once a second looks at what players carry, and what loads (a dropped item, a frame, a chest) is looked at as it does.
 * A stack that is not the registered one is removed and logged. A hammer that is lost goes back to the podium under a new id.
 */
public final class Mjolnir {
	private static final JsonStore<State> STORE = JsonStore.open("mjolnir.json", State.class, State::new);
	/** Sweeps in a row in which a held or dropped hammer was nowhere to be found. */
	private static int misses;
	private static boolean claimed;
	private static boolean sweeping;
	private static boolean seenThisPass;
	private static boolean ready;

	private Mjolnir() {
	}

	public static State state() {
		return STORE.get();
	}

	public static void changed() {
		STORE.markDirty();
	}

	static long now() {
		return System.currentTimeMillis();
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			state().ensure(UUID.randomUUID().toString(), now());
			changed();
			misses = 0;
			Tasks.every(20, Mjolnir::sweep);
			Podium.restore();
		});
		ServerChunkEvents.CHUNK_LOAD.register((level, chunk, fresh) -> {
			// The chunk is still being finished when this is told. Touching a chest in it waits for it to be, on the very thread that
			// would finish it, and the server never wakes up again. So the look comes a moment later.
			if (!fresh && chunk.getBlockEntities().values().stream().anyMatch(Container.class::isInstance)) {
				ChunkPos pos = chunk.getPos();
				Tasks.later(1, () -> judgeChunk(level, pos));
			}
		});
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity instanceof ItemEntity item) {
				// A drop spawns the entity before the slot it came from is cleared, so judge it a moment later.
				Tasks.later(2, () -> judgeEntity(item));
			} else if (entity instanceof ItemFrame frame) {
				Tasks.later(2, () -> judgeFrame(frame));
			}
		});
		ServerPlayerEvents.JOIN.register(player -> Tasks.later(10, () -> scan(player)));
		ServerPlayerEvents.LEAVE.register(Mjolnir::dropTestingCopies);
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("cca")
			.then(Commands.literal("mjolnir")
				.then(Commands.literal("where").requires(Perms.admin()).executes(c -> where(c.getSource())))
				.then(Commands.literal("return").requires(Perms.admin()).executes(c -> sendBack(c.getSource())))
				.then(Commands.literal("podium").requires(Perms.admin()).executes(c -> podium(c.getSource())))
				.then(Commands.literal("test").requires(Perms.admin()).executes(c -> testingCopy(c.getSource())))
				.then(Commands.literal("worthy").requires(Perms.admin())
					.then(Commands.argument("player", EntityArgument.player())
						.then(Commands.literal("on").executes(c -> worthy(c.getSource(), EntityArgument.getPlayer(c, "player"), true)))
						.then(Commands.literal("off").executes(c -> worthy(c.getSource(), EntityArgument.getPlayer(c, "player"), false))))))));
	}

	// Who may use it

	public static boolean worthy(ServerPlayer player) {
		return MjolnirRules.worthy(state().isWorthy(player.getStringUUID()), player.isCreative());
	}

	// Judging what is found

	/** Looks at one hammer somebody found and says whether it may stay. */
	private static Hammer.Fate judge(ItemStack stack, Where place, String key, @Nullable ServerPlayer owner) {
		State state = state();
		// A container that cannot say which it is (a double chest, a custom screen) takes the name the record has.
		String found = place == Where.CONTAINER && key.isBlank() && state.where == Where.CONTAINER ? state.key : key;
		if (Hammer.isTesting(stack)) {
			boolean fine = owner != null && place == Where.HELD && MjolnirRules.testingCopyValid(Hammer.testingOwner(stack), owner.getStringUUID(), owner.isCreative(), true);
			return fine ? Hammer.Fate.KEEP : Hammer.Fate.REMOVE;
		}
		String id = Hammer.uniqueId(stack);
		Verdict verdict = state.see(id, false, place, found);
		if (verdict == Verdict.KEEP && !(sweeping && claimed)) {
			claimed = true;
			seenThisPass = true;
			misses = 0;
			if (place == Where.HELD) {
				state.heldBy(key, owner == null ? state.lastHolderName : owner.getPlainTextName(), now());
			} else {
				state.touch(now());
			}
			changed();
			return Hammer.Fate.KEEP;
		}
		if (verdict == Verdict.REMOVE && id != null && id.equals(state.id) && state.where != Where.PODIUM && !(sweeping && claimed) && !recordedPlaceHolds()) {
			adopt(place, key, owner);
			claimed = true;
			seenThisPass = true;
			misses = 0;
			return Hammer.Fate.KEEP;
		}
		CivilCraft.LOGGER.warn("Took a copy of Mjolnir away from {} {} ({})", place, key, id == null ? "no id" : id.equals(state.id) ? "a second one of the registered id" : "an old or made up id");
		return Hammer.Fate.REMOVE;
	}

	private static void adopt(Where place, String key, @Nullable ServerPlayer owner) {
		State state = state();
		switch (place) {
			case HELD -> state.heldBy(key, owner == null ? state.lastHolderName : owner.getPlainTextName(), now());
			case CONTAINER -> state.storedIn(key, now());
			default -> state.touch(now());
		}
		changed();
	}

	/** Whether the real hammer is still where the record says it is, so that another one found elsewhere has to be a copy. */
	private static boolean recordedPlaceHolds() {
		State state = state();
		String id = state.id;
		switch (state.where) {
			case HELD -> {
				ServerPlayer holder = player(state.key);
				return holder == null || carries(holder, id);
			}
			case DROPPED -> {
				return dropped() != null;
			}
			case CONTAINER -> {
				return containerHolds(state.key, id);
			}
			default -> {
				return true;
			}
		}
	}

	private static @Nullable ServerPlayer player(String uuid) {
		try {
			return Tasks.server().getPlayerList().getPlayer(UUID.fromString(uuid));
		} catch (IllegalArgumentException e) {
			return null;
		}
	}

	private static boolean carries(ServerPlayer player, String id) {
		Inventory inventory = player.getInventory();
		for (int i = 0; i < inventory.getContainerSize(); i++) {
			if (Hammer.holds(inventory.getItem(i), id)) {
				return true;
			}
		}
		return Hammer.holds(player.containerMenu.getCarried(), id);
	}

	/** The item entity of a dropped hammer, or null when there is none. */
	private static @Nullable ItemEntity dropped() {
		State state = state();
		try {
			UUID entity = UUID.fromString(state.key);
			for (ServerLevel level : Tasks.server().getAllLevels()) {
				if (level.getEntity(entity) instanceof ItemEntity item && !item.isRemoved()) {
					return item;
				}
			}
		} catch (IllegalArgumentException ignored) {
		}
		return null;
	}

	/** Whether a container named by a key still holds the hammer. A container that cannot be looked at is taken to. */
	private static boolean containerHolds(String key, String id) {
		if (key == null || key.isBlank()) {
			return false;
		}
		try {
			if (key.startsWith("echest:")) {
				ServerPlayer owner = player(key.substring(7));
				return owner == null || holdsIn(owner.getEnderChestInventory(), id);
			}
			if (key.startsWith("frame:")) {
				UUID uuid = UUID.fromString(key.substring(6));
				for (ServerLevel level : Tasks.server().getAllLevels()) {
					if (level.getEntity(uuid) instanceof ItemFrame frame) {
						return Hammer.holds(frame.getItem(), id);
					}
				}
				return false;
			}
			String[] parts = key.split("\\|");
			if (parts.length == 4) {
				ServerLevel level = level(parts[0]);
				BlockPos pos = new BlockPos(Integer.parseInt(parts[1]), Integer.parseInt(parts[2]), Integer.parseInt(parts[3]));
				if (level == null || !level.hasChunkAt(pos)) {
					return true;
				}
				return level.getBlockEntity(pos) instanceof Container container && holdsIn(container, id);
			}
		} catch (RuntimeException e) {
			return true;
		}
		return true;
	}

	private static boolean holdsIn(Container container, String id) {
		for (int i = 0; i < container.getContainerSize(); i++) {
			if (Hammer.holds(container.getItem(i), id)) {
				return true;
			}
		}
		return false;
	}

	public static @Nullable ServerLevel level(String dimension) {
		return Tasks.server().getLevel(ResourceKey.create(Registries.DIMENSION, Identifier.parse(dimension)));
	}

	private static String key(BlockEntity entity) {
		BlockPos pos = entity.getBlockPos();
		return entity.getLevel().dimension().identifier() + "|" + pos.getX() + "|" + pos.getY() + "|" + pos.getZ();
	}

	/** Judges a stack and everything nested in it. Returns what to do with the stack itself. */
	private static Hammer.Fate vet(ItemStack stack, Where place, String key, @Nullable ServerPlayer owner) {
		if (stack.isEmpty()) {
			return Hammer.Fate.KEEP;
		}
		if (Hammer.is(stack)) {
			return judge(stack, place, key, owner);
		}
		Hammer.sift(stack, inside -> judge(inside, place, key, owner));
		return Hammer.Fate.KEEP;
	}

	private static void scan(ServerPlayer player) {
		String uuid = player.getStringUUID();
		Inventory inventory = player.getInventory();
		for (int i = 0; i < inventory.getContainerSize(); i++) {
			ItemStack stack = inventory.getItem(i);
			if (vet(stack, Where.HELD, uuid, player) == Hammer.Fate.REMOVE) {
				inventory.setItem(i, ItemStack.EMPTY);
			}
		}
		ItemStack carried = player.containerMenu.getCarried();
		if (vet(carried, Where.HELD, uuid, player) == Hammer.Fate.REMOVE) {
			player.containerMenu.setCarried(ItemStack.EMPTY);
		}
		Container echest = player.getEnderChestInventory();
		for (int i = 0; i < echest.getContainerSize(); i++) {
			if (vet(echest.getItem(i), Where.CONTAINER, "echest:" + uuid, player) == Hammer.Fate.REMOVE) {
				echest.setItem(i, ItemStack.EMPTY);
			}
		}
		if (player.containerMenu != player.inventoryMenu) {
			for (Slot slot : player.containerMenu.slots) {
				if (slot.container == inventory || !slot.hasItem()) {
					continue;
				}
				String key = slot.container instanceof BlockEntity block ? key(block) : slot.container instanceof Inventory other ? other.player.getStringUUID() : "";
				Where place = slot.container instanceof Inventory ? Where.HELD : Where.CONTAINER;
				if (vet(slot.getItem(), place, key, null) == Hammer.Fate.REMOVE) {
					slot.set(ItemStack.EMPTY);
				}
			}
		}
	}

	/** Testing copies belong to a creative player who is here. */
	private static void dropTestingCopies(ServerPlayer player) {
		Inventory inventory = player.getInventory();
		for (int i = 0; i < inventory.getContainerSize(); i++) {
			if (Hammer.isTesting(inventory.getItem(i))) {
				inventory.setItem(i, ItemStack.EMPTY);
			}
		}
	}

	static void judgeEntity(ItemEntity entity) {
		if (entity.isRemoved()) {
			return;
		}
		ItemStack stack = entity.getItem();
		if (stack.isEmpty()) {
			return;
		}
		String key = entity.getStringUUID();
		boolean hammer = Hammer.is(stack);
		ItemStack copy = hammer ? stack : stack.copy();
		if (vet(copy, Where.DROPPED, key, null) == Hammer.Fate.REMOVE) {
			entity.discard();
			return;
		}
		if (!hammer) {
			if (!ItemStack.matches(copy, stack)) {
				entity.setItem(copy);
			}
			return;
		}
		if (Hammer.isTesting(stack)) {
			return;
		}
		State state = state();
		entity.setPermanentlyInvulnerable(true);
		entity.setUnlimitedLifetime();
		entity.setGlowingTag(true);
		if (state.where != Where.DROPPED || !key.equals(state.key)) {
			state.droppedAs(key, entity.level().dimension().identifier().toString(), entity.getX(), entity.getY(), entity.getZ(), now());
		}
		changed();
	}

	private static void judgeFrame(ItemFrame frame) {
		if (frame.isRemoved() || frame.getItem().isEmpty()) {
			return;
		}
		ItemStack stack = frame.getItem().copy();
		if (vet(stack, Where.CONTAINER, "frame:" + frame.getStringUUID(), null) == Hammer.Fate.REMOVE) {
			frame.setItem(ItemStack.EMPTY);
		} else if (!ItemStack.matches(stack, frame.getItem())) {
			frame.setItem(stack);
		}
	}

	private static void judgeChunk(ServerLevel level, ChunkPos pos) {
		LevelChunk chunk = level.getChunkSource().getChunkNow(pos.x(), pos.z());
		if (chunk != null) {
			List.copyOf(chunk.getBlockEntities().values()).forEach(Mjolnir::judgeBlock);
		}
	}

	/** Looks through a container that is in the world. One nobody has opened yet holds no hammer, and looking in would roll its loot. */
	public static void judgeBlock(BlockEntity entity) {
		if (!(entity instanceof Container container) || entity.getLevel() == null || entity.getLevel().isClientSide()
			|| entity instanceof RandomizableContainer unopened && unopened.getLootTable() != null) {
			return;
		}
		for (int i = 0; i < container.getContainerSize(); i++) {
			if (vet(container.getItem(i), Where.CONTAINER, key(entity), null) == Hammer.Fate.REMOVE) {
				container.setItem(i, ItemStack.EMPTY);
			}
		}
	}

	// The once a second look

	/** One pass of the look at everything players carry. Package visible so a test can run it without waiting. */
	static void sweep() {
		State state = state();
		if (!state.registered() || !Config.get().mjolnir) {
			return;
		}
		claimed = false;
		seenThisPass = false;
		sweeping = true;
		List<ServerPlayer> players = new ArrayList<>(Tasks.server().getPlayerList().getPlayers());
		ServerPlayer holder = state.where == Where.HELD ? player(state.key) : null;
		if (holder != null) {
			players.remove(holder);
			players.add(0, holder);
		}
		for (ServerPlayer player : players) {
			scan(player);
		}
		sweeping = false;
		watchDropped(state);
		if (state.where == Where.HELD && holder != null && !seenThisPass) {
			misses++;
			if (misses >= 3) {
				lose(Loss.GONE_MISSING);
			}
		}
		if (state.awayTooLong(now(), Config.get().mjolnirAwayDays)) {
			lose(Loss.AWAY_TOO_LONG);
		}
		Podium.sync();
	}

	/** A hammer on the ground that is burning, in lava or among cactus, or that fell out of the world, is lost. */
	private static void watchDropped(State state) {
		if (state.where != Where.DROPPED) {
			return;
		}
		ItemEntity item = dropped();
		if (item == null) {
			ServerLevel level = level(state.dimension);
			if (level != null && level.hasChunkAt(BlockPos.containing(state.x, state.y, state.z))) {
				misses++;
				if (misses >= 2) {
					lose(state.y < level.getMinY() + 2 ? Loss.VOID : Loss.DESTROYED);
				}
			}
			return;
		}
		misses = 0;
		state.droppedAs(item.getStringUUID(), item.level().dimension().identifier().toString(), item.getX(), item.getY(), item.getZ(), now());
		changed();
		Loss why = null;
		if (item.getY() < item.level().getMinY() - 2) {
			why = Loss.VOID;
		} else if (item.isInLava()) {
			why = Loss.LAVA;
		} else if (item.isOnFire()) {
			why = Loss.FIRE;
		} else if (item.level().getBlockState(item.blockPosition()).is(Blocks.CACTUS)) {
			why = Loss.CACTUS;
		}
		if (why != null) {
			item.discard();
			lose(why);
		}
	}

	// Loss and return

	/** Sends the hammer back to its podium under a new id. Every stack of the old id is a copy from now on. */
	static void lose(Loss reason) {
		State state = state();
		String holder = state.lastHolder;
		ItemEntity ground = state.where == Where.DROPPED ? dropped() : null;
		state.backToPodium(UUID.randomUUID().toString(), now());
		misses = 0;
		changed();
		CivilCraft.LOGGER.info("Mjolnir went back to its podium: {}", reason);
		if (ground != null) {
			ground.discard();
		}
		ServerPlayer player = holder.isBlank() ? null : player(holder);
		if (player != null && reason != Loss.ADMIN) {
			Txt.send(player, "&7It is back where it was. It was never yours to keep.");
		}
		Podium.sync();
	}

	// Commands

	private static int where(CommandSourceStack source) {
		State state = state();
		String text = switch (state.where) {
			case PODIUM -> "on its podium";
			case HELD -> "held by " + (state.lastHolderName.isBlank() ? state.key : state.lastHolderName);
			case DROPPED -> "on the ground in " + state.dimension + " at " + Math.round(state.x) + " " + Math.round(state.y) + " " + Math.round(state.z);
			case CONTAINER -> "in a container (" + (state.key.isBlank() ? "not seen yet" : state.key) + ")";
		};
		source.sendSuccess(() -> Txt.of("&7Mjolnir is &f" + text + "&7. Last holder: &f" + (state.lastHolderName.isBlank() ? "nobody" : state.lastHolderName)), false);
		return 1;
	}

	private static int sendBack(CommandSourceStack source) {
		lose(Loss.ADMIN);
		source.sendSuccess(() -> Txt.of("&7Mjolnir is back on its podium."), true);
		return 1;
	}

	private static int podium(CommandSourceStack source) {
		ServerLevel level = source.getLevel();
		Vec3 at = source.getPosition();
		Podium.place(level, BlockPos.containing(at));
		source.sendSuccess(() -> Txt.of("&7The podium stands where you are. Mjolnir &f" + (state().where == Where.PODIUM ? "is on it." : "is somewhere else for now.")), true);
		return 1;
	}

	private static int testingCopy(CommandSourceStack source) {
		ServerPlayer player = source.getPlayer();
		if (player == null || !player.isCreative()) {
			source.sendFailure(Txt.of("&cOnly a creative player can make a testing copy."));
			return 0;
		}
		player.getInventory().add(Hammer.testing(player.getStringUUID()));
		source.sendSuccess(() -> Txt.of("&7A testing copy. It is not the real one and it goes when you leave creative."), false);
		return 1;
	}

	private static int worthy(CommandSourceStack source, ServerPlayer target, boolean on) {
		boolean changed = state().setWorthy(target.getStringUUID(), on);
		if (changed) {
			changed();
		}
		String name = target.getPlainTextName();
		source.sendSuccess(() -> Txt.of("&f" + name + (on ? " &7is worthy." : " &7is no longer worthy.") + (changed ? "" : " &8(It was already so.)")), true);
		return 1;
	}
}
