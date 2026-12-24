package com.civilcraft.items.ability;

import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Trigger;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import net.minecraft.commands.arguments.EntityAnchorArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** A place of its own over the End, where no other test and no spawned creature is. */
public final class Site {
	private static final int HIGH = 180;
	/** How many sites there are so far. Each stands far from the others, since clearing one up takes away whatever is within forty blocks. */
	private static int sites;

	public final GameTestHelper helper;
	public final ServerLevel level;
	public final BlockPos floor;
	public final ServerPlayer player;
	private final List<Job> jobs = new ArrayList<>();
	private int age;
	private Runnable asleep;
	private Runnable each;

	private record Job(int when, Runnable what) {
	}

	public Site(GameTestHelper helper, String name) {
		this.helper = helper;
		helper.onEachTick(this::tick);
		MinecraftServer server = helper.getLevel().getServer();
		level = server.getLevel(Level.END);
		floor = new BlockPos(20_000 + 160 * sites++, HIGH, 20_000);
		for (int x = -1; x <= 2; x++) {
			for (int z = -1; z <= 3; z++) {
				level.setChunkForced((floor.getX() >> 4) + x, (floor.getZ() >> 4) + z, true);
			}
		}
		ground(-4, 4, -4, 12);
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), name), false);
		player = new ServerPlayer(server, level, cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		server.getPlayerList().placeNewPlayer(connection, player, cookie);
		player.teleportTo(level, floor.getX() + 0.5, HIGH + 1, floor.getZ() + 0.5, Set.of(), 0, 0, true);
		player.setOnGround(true);
		// Whoever joins the test server is in creative, and no creature goes after somebody who is.
		player.setGameMode(GameType.SURVIVAL);
	}

	public void ground(int x0, int x1, int z0, int z1) {
		for (BlockPos pos : BlockPos.betweenClosed(floor.offset(x0, 0, z0), floor.offset(x1, 0, z1))) {
			level.setBlock(pos, Blocks.STONE.defaultBlockState(), 2);
		}
	}

	public BlockPos at(int x, int y, int z) {
		return floor.offset(x, y, z);
	}

	public <T extends Mob> T mob(EntityType<T> type, double x, double z) {
		T mob = type.create(level, EntitySpawnReason.COMMAND);
		mob.snapTo(floor.getX() + 0.5 + x, HIGH + 1, floor.getZ() + 0.5 + z, 0, 0);
		mob.setPersistenceRequired();
		level.addFreshEntity(mob);
		return mob;
	}

	/** Uses the thing in the hand on a block, a creature or nothing, past mana and waiting. */
	public boolean use(Predicate<AbilityUse> how, AbilityContext on) {
		ItemStack held = player.getMainHandItem();
		CustomItem item = CustomItems.of(held);
		return how.test(new AbilityUse(player, held, item, item.abilities(false).getFirst(), Trigger.RIGHT_CLICK, on));
	}

	public ItemStack hold(String id) {
		player.setItemSlot(EquipmentSlot.MAINHAND, CustomItems.stack(id, 1));
		return player.getMainHandItem();
	}

	public void look(BlockPos pos, Direction face) {
		player.lookAt(EntityAnchorArgument.Anchor.EYES, Vec3.atCenterOf(pos).add(face.getUnitVec3().scale(0.49)));
	}

	public void check(boolean holds, String what) {
		helper.assertTrue(holds, what);
	}

	/** What has become of the player, for a line that says why something they started is over. */
	public String player() {
		return "removed " + player.isRemoved() + ", gone " + player.hasDisconnected() + ", health " + player.getHealth() + ", in " + player.level().dimension().identifier()
			+ " at " + player.position();
	}

	/**
	 * Runs this as soon as whatever stands here moves. Ground that was only just asked for takes a moment to wake. The game's own list of
	 * what to run when must not grow while it is gone through, so a site keeps a list of its own.
	 */
	public void awake(Runnable then) {
		asleep = then;
	}

	public void later(int ticks, Runnable what) {
		jobs.add(new Job(age + ticks, what));
	}

	public void each(Runnable what) {
		each = what;
	}

	private void tick() {
		age++;
		if (asleep != null && level.isPositionEntityTicking(floor) && level.isPositionEntityTicking(at(0, 0, 9))) {
			Runnable then = asleep;
			asleep = null;
			then.run();
		}
		if (each != null) {
			each.run();
		}
		for (Job job : List.copyOf(jobs)) {
			if (job.when <= age) {
				jobs.remove(job);
				job.what.run();
			}
		}
	}

	public void done() {
		for (Act act : List.copyOf(Act.all(Act.class))) {
			if (act.owner == player) {
				act.finish(true);
			}
		}
		level.getServer().getPlayerList().remove(player);
		level.getEntitiesOfClass(Mob.class, new AABB(floor).inflate(40)).forEach(Mob::discard);
		for (BlockPos pos : BlockPos.betweenClosed(at(-6, -1, -6), at(6, 6, 30))) {
			if (!level.getBlockState(pos).isAir()) {
				level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2 | 16);
			}
		}
		level.getEntitiesOfClass(ItemEntity.class, new AABB(floor).inflate(40)).forEach(ItemEntity::discard);
		helper.succeed();
	}
}
