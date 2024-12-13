from matplotlib import pyplot
from core import utils
from PIL import Image

def generate_scatter_chart(value1, value2):
    """Generate a scatter chart"""

    assert len(value1) == len(value2)

    fig = pyplot.figure(facecolor='#FFFFFF')

    fig.add_axes = pyplot.scatter(value1, value2)

    filename = _save_graph(fig)

    _resize_graph(filename, 300)

    return filename

def generate_pie_chart(labels, values, colours):
    """ Generate a pie chart.

        labels: A list containing the labels for each segment of the pie
        values: A list containing the values for each segment of the pie
        colours: A list containing the colours for each segment of the pie
    """
    assert len(labels) == len(values), 'Length of labels is not the same as the length of values'

    assert len(labels) == len(colours), 'Length of labels is not the same as the length of colours'

    fig = pyplot.figure(facecolor='#FFFFFF')

    axis = pyplot.subplot(111)

    # This functions is used to only displayed a label if the value is greater than 3%
    def label_function(pct):
        if pct > 3:
            return '%.0f%%' % pct
        else:
            return ''

    patches, texts, auto_texts = axis.pie(values, colors=colours, autopct=label_function, startangle=90)

    # This removes the lines around the segments in the pie chart
    for p in patches:
        p.set_lw(0)

    box = axis.get_position()

    axis.set_position([box.x0, box.y0 + box.height * 0.1, box.width, box.height])

    _add_legend(axis, labels, 0.5, -0.25)

    lg = axis.legend(labels, bbox_to_anchor=(0.5, -0.25), loc="lower center", ncol=3)
    lg.draw_frame(False)

    # Set aspect ratio to be equal so that pie is drawn as a circle.
    axis.axis('equal')

    filename = _save_graph(fig)

    _resize_graph(filename, 300)

    return filename


def generate_horizontal_bar_chart(category_labels, series_labels, data, colours):
    """ Generate a horizontal bar chart.

        category_labels: The name of each row in the horizontal bar chart
        series_labels: The name of each data series in the horizontal bar chart
        data: The series data
        colours: The colour to assign to each data series
    """
    fig = pyplot.figure()

    axis = fig.add_axes([0.1, 0.2, 0.9, 0.8])

    status_count = len(data[0])

    x = xrange(status_count)

    # In a stacked bar graph, each series must be added to previous so it is plotted correctly
    # So for example if the values are Pass=60, Fail=20, No Run=10
    # Then we actually plot Pass=60, Fail=80, No Run=90
    # The "left" array stores the cumulative total for each series
    # This statement initialises the cumulative total for each series to zero
    left = [0] * status_count

    for i in range(0, len(data)):
        rectangles = axis.barh(x, data[i], align='center', color=colours[i], left=left)

        # Remove the line around the rectangle
        for r in rectangles:
            r.set_lw(0)

        for j in range(0, len(data[i])):
            left[j] += data[i][j]

    _add_legend(axis, series_labels, 0.5, -0.3)

    axis.invert_yaxis()
    axis.set_yticks(x)
    axis.set_yticklabels(category_labels)

    filename = _save_graph(fig)

    _resize_graph(filename, 600)

    return filename


def generate_line_chart(series_labels, category_labels, data):
    """ Generate a line chart. """

    fig = pyplot.figure(facecolor='#FFFFFF')

    axis = fig.add_axes([0.1, 0.2, 0.8, 0.7])

    x = range(1, len(category_labels) + 1)

    for i in range(0, len(data)):
        axis.plot(x, data[i])

    x1, x2, y1, y2 = pyplot.axis()
    pyplot.axis([1, len(category_labels), y1, y2])
    pyplot.xticks(x, category_labels)

    _add_legend(axis, series_labels, 0.5, -0.275, 5)

    filename = _save_graph(fig)

    _resize_graph(filename, 600)

    return filename


def _add_legend(axis, labels, x_offset, y_offset, ncol=3):
    """ Add the a legend to the chart. """

    lg = axis.legend(labels, bbox_to_anchor=(x_offset, y_offset), loc="lower center", ncol=ncol)
    lg.draw_frame(False)


def _save_graph(fig):
    """ Save the graph as a png file in a temporary file. """

    filename = utils.get_temp_file()
    filename += '.png'

    fig.savefig(filename, bbox_inches='tight', facecolor='#FFFFFF')

    return filename


def _resize_graph(filename, maximum_dimension):
    """ Resize the graph preserving aspect ratio so neither x or y size is greater than maximum dimension. """

    im = Image.open(filename)
    im.thumbnail((maximum_dimension, maximum_dimension), Image.ANTIALIAS)
    im.save(filename, 'PNG')
