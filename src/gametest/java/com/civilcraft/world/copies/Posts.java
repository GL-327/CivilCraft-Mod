package com.civilcraft.world.copies;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.AABB;

/** Says where the people of a structure started: how far over or under the level somebody walks in at, and under a roof or in the open. */
public final class Posts {
	private Posts() {
	}

	public static String of(ServerLevel level, CopySites.Placed placed) {
		int floor = placed.y() + placed.sink() + 1;
		List<String> people = new ArrayList<>();
		AABB box = new AABB(placed.x(), placed.y() - 4, placed.z(), placed.x() + placed.width(), placed.y() + placed.spec().sizeY() + 4, placed.z() + placed.depth());
		for (Mob mob : level.getEntitiesOfClass(Mob.class, box, mob -> mob.entityTags().contains(Packs.TAG) && mob.isPersistenceRequired())) {
			BlockPos at = mob.blockPosition();
			people.add(String.format(Locale.ROOT, "%+d %s%s", at.getY() - floor, level.canSeeSky(at) ? "open" : "roofed", mob.isInWall() ? " IN A WALL" : ""));
		}
		return people.size() + " of " + placed.guards().size() + " people, " + people;
	}
}
