'use strict';

import { readfile } from 'fs';
import { cursor } from 'uci';

return { 'cortex.setup': { status: { call: function() {
	let password_set = false;
	for (let line in split(readfile('/etc/shadow') ?? '', '\n')) {
		const fields = split(line, ':');
		if (fields[0] == 'root')
			password_set = !!fields[1] && !match(fields[1], /^(!|\*)/);
	}
	return { done: cursor().get('cortex', 'setup', 'done') != '0', password_set };
} } } };
