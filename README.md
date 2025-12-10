# yams
An attempt at yet another media server, freedome source but in python.

## prototype project
- Once all the features are baked in, may redo the same in nim and check out the difference in size, performance, resource consumption etc.,

# Goals
## stage1
1. private local media server to manage Images, videos and music
2. an alternate to plex media server, jellyfin
3. A desktop/server application to manage media

# findings
1. python or may be any HLL is not suitable for media server applications, due to high resource consumption and performance issues.
2. media server applications are better suited to be written in low level languages like C, C++ or nim.
3. python is good for prototyping and building small applications, but not for client side GUI based applications which needs hardware interaction.
4. The size of the application, resource consumption are way higher than the one writte in LLL. The only advantage is faster development time.