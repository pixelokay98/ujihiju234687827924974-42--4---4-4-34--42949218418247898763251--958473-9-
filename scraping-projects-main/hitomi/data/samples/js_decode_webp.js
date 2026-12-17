"use strict";

var observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
                mutation.addedNodes.forEach(function(addedNode) {
                        if (addedNode.nodeType !== 1 || !addedNode.parentNode) {
                                return;
                        }
                        if (addedNode.tagName === 'IMG' 
                                && addedNode.src
                                && /\.webp$/.test(addedNode.src)
                        ) {
                                decode_webp(addedNode);
                        } else if (addedNode.tagName === 'PICTURE') {
                                for (let i = 0; i < addedNode.children.length; i++) {
                                        if (addedNode.children[i].tagName === 'IMG'
                                                && addedNode.children[i].src
                                                && /\.webp$/.test(addedNode.children[i].src)
                                        ) {
                                                decode_webp(addedNode.children[i]);
                                        }
                                }                            
                        }
                });
                switch (mutation.type) {
                        case "attributes":
                        switch (mutation.attributeName) {
                                case "src":
                                if (/\.webp$/.test(mutation.target.src)) {
                                        decode_webp(mutation.target);
                                }
                                break;
                        }
                        break;
                }
        });
});

var tested_has_webp_support = false;
var cached_has_webp_support = true;
var webp;
async function check_webp_support() {
        if (tested_has_webp_support) {
                return cached_has_webp_support;
        }
        
	const testImageSources = [
		"UklGRjIAAABXRUJQVlA4ICYAAACyAgCdASoCAAEALmk0mk0iIiIiIgBoSygABc6zbAAA/v56QAAAAA==", //basic
		//"UklGRh4AAABXRUJQVlA4TBEAAAAvAQAAAAfQ//73v/+BiOh/AAA=" //lossless
		//"UklGRlIAAABXRUJQVlA4WAoAAAASAAAAAAAAAAAAQU5JTQYAAAD/////AABBTk1GJgAAAAAAAAAAAAAAAAAAAGQAAABWUDhMDQAAAC8AAAAQBxAREYiI/gcA" //animated - the shim can't decode animated webp
	];
	
	const testImage = (src) => {
		return new Promise((resolve, reject) => {
			var img = document.createElement("img");
			img.onerror = error => resolve(false);
			img.onload = () => resolve(true);
			img.src = 'data:image/webp;base64,'+src;
		});
	};

	const results = await Promise.all(testImageSources.map(testImage));

	cached_has_webp_support = results.every(result => !!result);
	
	if (!cached_has_webp_support) {
                const m = await import('https://ltn.gold-usergeneratedcontent.net/webp.js');
                webp = new m.Webp();
                webp.Module.doNotCaptureKeyboard = true;
	}
	
	tested_has_webp_support = true;
	
	return cached_has_webp_support;
}

observer.observe(document.body, { subtree: true, childList: true, attributes: true });
check_webp_support().then((has_webp_support) => {
        if (has_webp_support) {
                observer.disconnect();
        } else {
                let images = document.querySelectorAll('img');
                images.forEach(function(img) {
                        if (/\.webp$/.test(img.src)) {
                                decode_webp(img);
                        }
                });
        }
});


function loadBinaryData(url) {
	return new Promise((resolve, reject) => {
		const xhr = new XMLHttpRequest();
		xhr.open("GET", url);
		xhr.responseType = "arraybuffer";

		xhr.onreadystatechange = () => {
			if (xhr.readyState == 4) {
				if (xhr.status == 200) {
					resolve(new Uint8Array(xhr.response));
				}
			}
		};

		xhr.send();
	});
}

function decode_webp(el) {
        check_webp_support().then((has_webp_support) => {
                if (has_webp_support) return;
                
                loadBinaryData(el.src).then((webpData) => {
                        const canvas = document.createElement("canvas");
                        webp.setCanvas(canvas);
                        webp.webpToSdl(webpData, webpData.length);
                        if (el) {
                                el.src = canvas.toDataURL();
                        }
                });
        });
}
