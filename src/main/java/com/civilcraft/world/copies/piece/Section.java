package com.civilcraft.world.copies.piece;

import com.civilcraft.world.copies.land.Column;

/**
 * What a shape is made of, one column at a time: given where the column falls in the shape, set its blocks. It must be a pure
 * function of {@code at}, so the same column comes out the same whichever chunk asks for it first.
 */
@FunctionalInterface
public interface Section {
	void lay(Column c, At at);

	/** This, then {@code next} over it. */
	default Section then(Section next) {
		return (c, at) -> {
			lay(c, at);
			next.lay(c, at);
		};
	}
}
