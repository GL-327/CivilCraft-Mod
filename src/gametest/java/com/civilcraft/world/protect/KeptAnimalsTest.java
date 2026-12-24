package com.civilcraft.world.protect;

import com.civilcraft.mobs.Mobs;
import com.civilcraft.world.protect.Protection.Action;
import com.civilcraft.world.protect.Protection.Verdict;
import java.util.List;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** What lives on somebody's land is as safe as what is built there. Every animal carries a level plate, and that must not make it fair game. */
public class KeptAnimalsTest {
	@GameTest(maxTicks = 40)
	public void whatLivesOnAClaimIsNotAnybodysToHurt(GameTestHelper helper) {
		ServerLevel level = helper.getLevel();
		BlockPos home = helper.absolutePos(new BlockPos(2, 2, 2));
		AABB claim = new AABB(home).inflate(4);
		Protection.addRule(query -> query.action() == Action.EXPLOSION && query.level() == level && claim.contains(Vec3.atCenterOf(query.pos())) ? Verdict.DENY : Verdict.PASS);
		Mob named = place(level, EntityTypes.COW, home);
		List<Mob> kept = List.of(named, place(level, EntityTypes.VILLAGER, home), place(level, EntityTypes.IRON_GOLEM, home), place(level, EntityTypes.WOLF, home));
		named.setCustomName(Component.literal("Ennis"));
		Mob monster = place(level, EntityTypes.HUSK, home), wave = Mobs.spawnTiered(EntityTypes.COW, level, Vec3.atBottomCenterOf(home), 5, 0, "kept-animals-test");
		for (Mob mob : kept) {
			helper.assertTrue(Mobs.storedProfile(mob) != null, Mobs.plainName(mob) + " has no plate");
			helper.assertTrue(Protection.isKept(mob), Mobs.plainName(mob) + " does not count as somebody's");
			float before = mob.getHealth();
			mob.hurtServer(level, level.damageSources().explosion(null, null), 3);
			helper.assertTrue(mob.getHealth() == before, Mobs.plainName(mob) + " was hurt by a blast on a claim");
		}
		helper.assertTrue(!Protection.isKept(monster) && !Protection.isKept(wave), "A monster or one of a wave counts as somebody's");
		float before = monster.getHealth();
		monster.hurtServer(level, level.damageSources().explosion(null, null), 3);
		helper.assertTrue(monster.getHealth() < before, "A monster on a claim cannot be hurt");
		Mobs.endOwner("kept-animals-test");
		kept.forEach(Mob::discard);
		monster.discard();
		helper.succeed();
	}

	private static Mob place(ServerLevel level, EntityType<? extends Mob> type, BlockPos at) {
		Mob mob = type.create(level, EntitySpawnReason.COMMAND);
		mob.snapTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0, 0);
		mob.setNoAi(true);
		level.addFreshEntity(mob);
		return mob;
	}
}
