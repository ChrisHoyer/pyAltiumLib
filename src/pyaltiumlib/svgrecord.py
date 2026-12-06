from pyaltiumlib.datatypes.coordinate import Coordinate, CoordinatePoint
import math

# Set up logging
import logging
logger = logging.getLogger(__name__)

class SvgRecordMixin:
    """
    SVG drawing helpers shared by schematic and PCB records.
    """

    def get_svg_arc_path(self, center, radius_x, radius_y, angle_start, angle_end) -> str:
        """
        This function returns the svg path data for an arc.

        :param tuple center: The center coordinates of the arc
        :param int radius_x: The x-radius of the arc
        :param int radius_y: The y-radius of the arc
        :param float angle_start: The start angle of the arc
        :param float angle_end: The end angle of the arc.

        :return: corresponding svg path data for arc
        :rtype: str
        """
        def degrees_to_radians(degrees):
            return (degrees * math.pi / 180) % (2*math.pi)

        angle_start = degrees_to_radians(angle_start)
        angle_stop = degrees_to_radians(angle_end)

        if angle_start == angle_stop:
            angle_stop -= 0.001

        start_x = center[0] + radius_x * math.cos(-angle_start)
        start_y = center[1] + radius_y * math.sin(-angle_start)
        end_x = center[0] + radius_x * math.cos(-angle_stop)
        end_y = center[1] + radius_y * math.sin(-angle_stop)

        # Set large_arc_flag based on the angle difference
        large_arc_flag = 1 if (angle_stop - angle_start) % (2 * math.pi) > math.pi else 0

        # Set sweep_flag to 0 for counterclockwise
        sweep_flag = 0

        path_data = (
            f"M {start_x},{start_y} "
            f"A {radius_x},{radius_y} 0 {large_arc_flag},{sweep_flag} {end_x},{end_y}"
        )
        return path_data

    def draw_bounding_box(self, graphic, offset: CoordinatePoint, zoom: float) -> None:
        """
        This function is triggered when the :code:`draw_bbox` parameter is set in
        :py:mod:`pyaltiumlib.libcomponent.LibComponent.draw_svg`.

        Draws a bounding box using the values given by :code:`get_bounding_box`
        for each record
        """
        try:
            bbox = self.get_bounding_box()
            if bbox is None:
                logger.warning("No bounding box available for record")
                return

            start = (bbox[0] * zoom) + offset
            end = (bbox[1] * zoom) + offset

            lower_left_x = min(start.x, end.x)
            lower_left_y = min(start.y, end.y)
            insert = CoordinatePoint( Coordinate(lower_left_x), Coordinate(lower_left_y) )

            size = start - end

            # zero width/height is normal for straight lines
            if size.y == 0 or size.x == 0:
                logger.debug(f"Flat bounding box: {size}")

            # Add rectangle to SVG
            graphic.add(
                graphic.rect(
                    insert=insert.to_int_tuple(),
                    size=[abs(x) for x in size.to_int_tuple()],
                    fill="none",
                    stroke="black",
                    stroke_width=1
                )
            )
        except Exception as e:
            logger.error(f"Failed to draw bounding box: {str(e)}")
