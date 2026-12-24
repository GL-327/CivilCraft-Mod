package com.civilcraft.tutorial;

import com.civilcraft.world.labs.Parts;
import java.util.List;
import java.util.Locale;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import org.jspecify.annotations.Nullable;

/** What the play test may see of the walk. It only reads: whatever a step waits for has to come from the client. */
public final class TutorialPeek {
	private TutorialPeek() {
	}

	/** The steps in order. */
	public static List<String> ids() {
		return Steps.ALL.stream().map(Step::id).toList();
	}

	/** The step they are on, or what became of the walk when they are on none: done, ended, paused or nothing yet. */
	public static String step(ServerPlayer player) {
		TutorialData data = Tutorial.data(player);
		return Flow.running(data) ? Flow.current(data).id() : data.state;
	}

	/** Whether standing close to its place is all the step asks for. */
	public static boolean walks(ServerPlayer player) {
		return Flow.current(Tutorial.data(player)).done().kind() == Done.Kind.NEAR;
	}

	/** Whether a press of sneak is all the step asks for. */
	public static boolean reads(ServerPlayer player) {
		return Flow.current(Tutorial.data(player)).done().kind() == Done.Kind.ACK;
	}

	/** How close is close, for a step that walks somewhere. */
	public static double reach(ServerPlayer player) {
		return Flow.current(Tutorial.data(player)).done().radius();
	}

	/** Where the step sends them, as the walk itself finds it, or null. Its height is NaN for a place that has none of its own. */
	public static double @Nullable [] place(ServerPlayer player) {
		Step step = Flow.current(Tutorial.data(player));
		Anchor.Pos at = Anchor.resolve(step.anchor(), step.fallback(), Tutorial.PLACES).pos();
		return at == null ? null : new double[] {at.x(), at.y(), at.z()};
	}

	/** Whether the step's own place was there, or a stand-in for it. */
	public static boolean found(ServerPlayer player) {
		Step step = Flow.current(Tutorial.data(player));
		return step.anchor().none() || Anchor.resolve(step.anchor(), step.fallback(), Tutorial.PLACES).found();
	}

	/** The name of the menu's page the step wants opened, in lower case, or null. */
	public static @Nullable String page(ServerPlayer player) {
		return Steps.entry(Flow.current(Tutorial.data(player)));
	}

	public static int coins(ServerPlayer player) {
		return Tutorial.data(player).coins;
	}

	/** How many practice segments and leaves they carry. */
	public static int[] parts(ServerPlayer player) {
		int[] held = new int[2];
		for (int slot = 0; slot < player.getInventory().getContainerSize(); slot++) {
			String part = PracticeItem.part(player.getInventory().getItem(slot));
			if (part != null) {
				held[part.equals(Parts.SEGMENT) ? 0 : 1] += player.getInventory().getItem(slot).getCount();
			}
		}
		return held;
	}

	/** How many practice parts lie on the ground around them. */
	public static int dropped(ServerPlayer player) {
		return player.level().getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(64), item -> PracticeItem.part(item.getItem()) != null).size();
	}

	/** One line about where they stand on the walk, for the log of a step that would not end. */
	public static String describe(ServerPlayer player) {
		double[] at = place(player);
		return String.format(Locale.ROOT, "at %.1f %.1f %.1f in %s, its place is %s%s", player.getX(), player.getY(), player.getZ(), player.level().dimension().identifier(),
			at == null ? "nowhere" : String.format(Locale.ROOT, "%.1f %.1f %.1f", at[0], at[1], at[2]), found(player) ? "" : " and was not found");
	}
}
