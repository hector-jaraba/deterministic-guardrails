# Storage boundary (accepted)

The domain module must never depend on storage, even through intermediate
modules. The CLI may use storage. The domain may use the model.
One known historical exception is pending migration. Prevent new paths
immediately and keep the existing direct ban in force.
