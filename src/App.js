import React, { useState } from "react";
import axios from "axios";
import "./App.css";
import { MapContainer, TileLayer, Marker, Polyline } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import { motion } from "framer-motion";

function App() {
  const [source, setSource] = useState("");
  const [destination, setDestination] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const res = await axios.post("http://127.0.0.1:5000/optimize-route", {
        source,
        destination,
      });
      setData(res.data);
    } catch (err) {
      alert("Error: " + (err.response?.data?.error || "Server error"));
    }
    setLoading(false);
  };

  return (
    <div className="main">

      {/* SIDEBAR */}
      <motion.div
        className="sidebar"
        initial={{ x: -100, opacity: 0 }}
        animate={{ x: 0, opacity: 1 }}
      >
        <h2>🚀 Smart Route AI</h2>

        <input
          placeholder="Enter Source"
          onChange={(e) => setSource(e.target.value)}
        />

        <input
          placeholder="Enter Destination"
          onChange={(e) => setDestination(e.target.value)}
        />

        <button onClick={handleSubmit}>
          {loading ? "Optimizing..." : "Optimize Route"}
        </button>

        {loading && <div className="loader"></div>}

        {/* RESULTS */}
        {data && (
          <>
            <h3>🤖 AI Decision</h3>

            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
            >
              {data.explanation}
            </motion.p>

            {data.routes.map((r, i) => (
              <motion.div
                className={`route ${r.type === data.best.type ? "best" : ""}`}
                key={i}
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
              >
                <h4>{r.type}</h4>

                <p>📍 {r.distance.toFixed(2)} km</p>
                <p>⏱ {r.time.toFixed(2)} mins</p>
                <p>⚡ {r.efficiency}</p>
                <p>🧠 {r.confidence}%</p>

                <div className="bar">
                  <div
                    className="fill"
                    style={{ width: `${Math.min(r.confidence, 100)}%` }}
                  ></div>
                </div>
              </motion.div>
            ))}
          </>
        )}
      </motion.div>

      {/* MAP */}
      <div className="map">
        {data && (
          <MapContainer
            center={data.source_coords}
            zoom={6}
            style={{ height: "100%", width: "100%" }}
          >
            <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
            <Marker position={data.source_coords} />
            <Marker position={data.dest_coords} />
            <Polyline positions={data.path} color="blue" />
          </MapContainer>
        )}
      </div>

    </div>
  );
}

export default App;