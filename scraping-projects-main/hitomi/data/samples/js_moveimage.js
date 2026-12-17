$(document).ready(function(){
    moveimages();
});

function moveimages() {
//     $(".dj-img2, .cg-img2, .anime-img2, .imageset-img2").hover(function(){
//         $(this).prev().stop(true, false).animate({right: "-100px"});
//     }, function() {
//         $(this).prev().animate({right: "2px"});
//     }); 
        ['dj', 'cg', 'anime', 'imageset'].map(area => {
                ['1', '2'].map(i => {
                        for (const div of document.getElementsByClassName(`${area}-img${i}`)) {
                                let img = div.getElementsByTagName('img')[0];
                                let source = div.getElementsByTagName('source')[0];
                                if (img && source) {
                                        img.oncontextmenu = () => {
                                                if (!/^data/i.test(img.currentSrc)) {
                                                        adapose_img(source);
                                                        return false;
                                                }
                                        };
                                }
                        }
                });
        });
}
