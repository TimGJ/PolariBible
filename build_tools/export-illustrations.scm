; GIMP 2.10 batch script. Use GIMP's compositor so that the upper artwork
; and caption layers keep the source file's positions, opacity and blend modes.
(define (prepare-layers layers count)
  (let loop ((index 0))
    (if (< index count)
        (let* ((layer (vector-ref layers index))
               (name (car (gimp-item-get-name layer))))
          (cond
            ((= (car (gimp-item-is-group layer)) TRUE)
             (let ((children (gimp-item-get-children layer)))
               (prepare-layers (cadr children) (car children))))
            ((or (= (car (gimp-item-is-text-layer layer)) TRUE)
                 (string-ci=? name "caption")
                 (string-ci=? name "captions"))
             (gimp-item-set-visible layer TRUE)))
          (gimp-message
            (string-append "Layer: " name
              (if (= (car (gimp-item-get-visible layer)) TRUE) " (visible)" " (hidden)")))
          (loop (+ index 1))))))

(define (export-illustration source)
  (let* ((image (car (gimp-file-load RUN-NONINTERACTIVE source source)))
         (layers (gimp-image-get-layers image))
         (dest (string-append "build/images/" (substring source 0 (- (string-length source) 4)) ".png")))
    (gimp-message (string-append "Exporting " source))
    (prepare-layers (cadr layers) (car layers))
    (let ((merged (car (gimp-image-merge-visible-layers image CLIP-TO-IMAGE))))
      (file-png-save-defaults RUN-NONINTERACTIVE image merged dest dest))
    (gimp-image-delete image)))

(for-each export-illustration (cadr (file-glob "*.xcf" 0)))
