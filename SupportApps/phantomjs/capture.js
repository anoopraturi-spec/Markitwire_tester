var system = require('system');
var address, output;

if (system.args.length < 3 || system.args.length > 5) {
    console.log('Usage: capture.js URL filename');
    phantom.exit(1);
} else {
    address = system.args[1];
    output = system.args[2];

	var page = require('webpage').create();
	  page.open(address, function() {
	  page.evaluate(function() {document.body.bgColor = 'white';});
	  page.render(output);
	  phantom.exit();
	});
}