#!/bin/sh
echo "$$" > crown.pid
exec "$@"
