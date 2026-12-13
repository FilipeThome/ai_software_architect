workspace "{{title}}" "TODO(architect): one-line description" {

    model {
        user = person "TODO(architect)" "Primary actor"
        system = softwareSystem "{{title}}" {
            app = container "TODO(architect)" "Responsibility" "Technology"
        }
        user -> app "TODO(architect)" "HTTPS"
    }

    views {
        systemContext system "Context" {
            include *
            autoLayout lr
        }
        container system "Containers" {
            include *
            autoLayout lr
        }
        theme default
    }
}
